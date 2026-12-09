"""Deliver one standalone HTML file and verify its media ledger."""

import argparse
import base64
import codecs
import errno
import hashlib
import json
import mimetypes
import os
import posixpath
import re
import shutil
import stat
import sys
import tempfile
import unicodedata
from contextlib import ExitStack
from dataclasses import dataclass, field
from html.entities import html5
from html.parser import HTMLParser
from pathlib import Path, PureWindowsPath
from urllib.parse import quote, unquote, urlsplit
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile

URL_PADDING = "".join(chr(value) for value in range(33))
NAMED_REFERENCE = re.compile("&(?:" + "|".join(sorted(html5, key=len, reverse=True)) + ")")


def protect_ambiguous_reference(match):
    # In attributes, browsers keep a semicolonless name literal before alphanumerics
    # or '='. HTMLParser otherwise unescapes it using the rules for ordinary text.
    token = match.group()
    following = match.string[match.end() : match.end() + 1]
    if not token.endswith(";") and (
        following == "=" or (following.isascii() and following.isalnum())
    ):
        return "&amp;" + token[1:]
    return token


def digest(stream):
    checksum = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        checksum.update(block)
    return checksum.hexdigest()


def is_link(info):
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def public_files(root, private_files=()):
    files = {}
    portable_names = set()
    private_ids = set()
    for private in private_files:
        if private.exists():
            info = private.stat()
            private_ids.add((info.st_dev, info.st_ino))
    pending = list(root.iterdir())
    while pending:
        path = pending.pop()
        relative = path.relative_to(root)
        stem = path.name.partition(".")[0].rstrip(" ").upper()
        if (
            re.search(r'[<>:"|?*\x00-\x1f]', path.name)
            or path.name.endswith((" ", "."))
            or re.fullmatch(r"CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[0-9¹²³]", stem)
        ):
            raise ValueError(f"Archive entry is not portable to Windows: {relative}")
        portable = unicodedata.normalize("NFC", relative.as_posix().casefold())
        if portable in portable_names:
            raise ValueError(f"Archive paths collide on a case-insensitive filesystem: {relative}")
        portable_names.add(portable)
        info = path.lstat()
        if is_link(info) or root not in path.resolve().parents:
            raise ValueError(f"Use a clean web root; remove private or linked entry: {relative}")
        if path.name == ".DS_Store" and stat.S_ISREG(info.st_mode):
            continue
        if any(
            part.startswith(".") or part in {"node_modules", "__pycache__"} or "\\" in part
            for part in relative.parts
        ):
            raise ValueError(f"Use a clean web root; remove private or linked entry: {relative}")
        if stat.S_ISDIR(info.st_mode):
            pending.extend(path.iterdir())
            continue
        if not stat.S_ISREG(info.st_mode) or PureWindowsPath(str(relative)).drive:
            raise ValueError(f"Unsupported archive entry: {relative}")
        if (info.st_dev, info.st_ino) in private_ids:
            raise ValueError(f"Remove the private file alias from the web root: {relative}")
        files[relative.as_posix()] = info
    if "index.html" not in files or not files["index.html"].st_size:
        raise ValueError("The web root needs a non-empty index.html")
    return dict(sorted(files.items()))


def windows_open_path(stream):
    """Ask Windows for the final path of this handle, without reopening its name."""
    import ctypes
    import msvcrt
    from ctypes import wintypes

    get_name = ctypes.WinDLL("kernel32", use_last_error=True).GetFinalPathNameByHandleW
    get_name.argtypes = [wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD]
    get_name.restype = wintypes.DWORD
    handle = msvcrt.get_osfhandle(stream.fileno())
    size = get_name(handle, None, 0, 0)
    if not size:
        raise ctypes.WinError(ctypes.get_last_error())
    buffer = ctypes.create_unicode_buffer(size + 1)
    written = get_name(handle, buffer, len(buffer), 0)
    if not written or written >= len(buffer):
        raise OSError("Unable to verify the opened file path")
    path = buffer.value.removeprefix("\\\\?\\")
    if path.startswith("UNC\\"):
        path = "\\\\" + path[4:]
    return Path(path)


def copy_verified_file(root, root_fd, name, expected, destination):
    with ExitStack() as stack:
        if os.name == "nt":
            source = stack.enter_context((root / name).open("rb"))
            if windows_open_path(source) != root / name:
                raise ValueError(f"Source moved outside the selected web root: {name}")
        else:
            parent_fd = root_fd
            parts = Path(name).parts
            for part in parts[:-1]:
                parent_fd = os.open(
                    part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent_fd
                )
                stack.callback(os.close, parent_fd)
            fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent_fd)
            source = stack.enter_context(os.fdopen(fd, "rb"))
        opened = os.fstat(source.fileno())
        if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(opened, expected):
            raise ValueError(f"Source changed since the web root was inspected: {name}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as out:
            shutil.copyfileobj(source, out)
        end = os.fstat(source.fileno())
        if (opened.st_size, opened.st_mtime_ns, opened.st_ctime_ns) != (
            end.st_size,
            end.st_mtime_ns,
            end.st_ctime_ns,
        ):
            raise ValueError(f"Source changed while staging: {name}")
        os.chmod(destination, (opened.st_mode & 0o777) | stat.S_IRUSR)
        os.utime(destination, ns=(opened.st_atime_ns, opened.st_mtime_ns))


def image_candidates(value, fallback=None):
    # HTML collects the URL up to ASCII whitespace. Commas inside it can be
    # part of a data URL or filename; only trailing commas delimit a bare URL.
    space = " \t\n\r\f"
    token = re.compile(r"[^ \t\n\r\f]+")
    offset = 0
    urls = []
    while offset < len(value):
        if value[offset] in space + ",":
            offset += 1
            continue
        match = token.match(value, offset)
        url = match.group()
        offset = match.end()
        descriptor = ""
        if not url.endswith(","):
            # Valid width and density descriptors contain no commas.
            comma = value.find(",", offset)
            end = len(value) if comma < 0 else comma
            descriptor = value[offset:end].strip(space)
            offset = end + 1
        if not descriptor:
            fallback = None
        elif re.fullmatch(r"(?:[0-9]+w(?:\s+[0-9]+h)?|[0-9]+h\s+[0-9]+w)", descriptor):
            if any(not part[:-1].strip("0") for part in descriptor.split()):
                continue
            fallback = None
        elif re.fullmatch(r"-?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?x", descriptor):
            density = float(descriptor[:-1])
            if density < 0:
                continue
            if density == 1:
                fallback = None
        else:
            continue  # The browser drops this candidate and considers the others.
        urls.append(url.rstrip(","))
    has_srcset = bool(urls)
    if fallback:
        urls.append(fallback)
    return urls, has_srcset


@dataclass
class NativeSources:
    candidates: list = field(default_factory=list)
    source_sequence: list = field(default_factory=list)


@dataclass
class Picture(NativeSources):
    before_image: list = field(default_factory=list)
    has_image: bool = False
    unconditional_source: bool = False
    all_viewport_source: bool = False
    fallback: str = ""
    fallback_candidates: list = field(default_factory=list)


class LocalResources(HTMLParser):
    SHADOW_HOSTS = set(
        "article aside blockquote body div footer h1 h2 h3 h4 h5 h6 header main nav p section span".split()
    )
    RESERVED_CUSTOM_NAMES = set(
        "annotation-xml color-profile font-face font-face-src font-face-uri font-face-format font-face-name missing-glyph".split()
    )
    VOID_ELEMENTS = set(
        "area base br col embed hr img input link meta param source track wbr".split()
    )
    # Older supported Python versions tokenize markup inside RCDATA as real elements.
    CDATA_CONTENT_ELEMENTS = tuple(
        set(HTMLParser.CDATA_CONTENT_ELEMENTS)
        | {"textarea", "title", "xmp", "iframe", "noembed", "noframes", "noscript", "plaintext"}
    )

    def __init__(self, check_frame_fallbacks=False, standalone=False):
        super().__init__()
        self.standalone = standalone
        self.check_frame_fallbacks = check_frame_fallbacks
        self.frame_documents = []
        self.urls = []
        self.placements = []
        self.parents = []
        self.template_depth = 0
        self.shadow_hosts = set()

    def ensure_body(self):
        # Non-head content creates an implicit body in documents that omit its
        # start tag. Keep it on the stack so top-level shadow roots have a host.
        if self.parents and self.parents[-1][0] == "head":
            self.parents.pop()
        if not self.parents or self.parents[-1][0] == "html":
            self.parents.append(("body", None, False, None))

    def handle_data(self, data):
        if not self.template_depth and data.strip():
            self.ensure_body()

    def handle_starttag(self, tag, pairs):
        if self.template_depth:
            if tag == "template":
                self.template_depth += 1
            return
        if tag not in {
            "html",
            "head",
            "body",
            "base",
            "basefont",
            "bgsound",
            "link",
            "meta",
            "title",
            "noscript",
            "noframes",
            "style",
            "script",
            "template",
        }:
            self.ensure_body()
        # HTML in-body parsing closes a paragraph before these block starts.
        # Otherwise a previous paragraph's shadow root can hide a body sibling.
        # Follow the WHATWG in-body parsing and button-scope rules.
        if tag in {
            "address",
            "article",
            "aside",
            "blockquote",
            "center",
            "details",
            "dialog",
            "dir",
            "div",
            "dl",
            "fieldset",
            "figcaption",
            "figure",
            "footer",
            "header",
            "hgroup",
            "main",
            "menu",
            "nav",
            "ol",
            "p",
            "search",
            "section",
            "summary",
            "ul",
            "h1",
            "h2",
            "h3",
            "h4",
            "h5",
            "h6",
            "pre",
            "listing",
            "hr",
            "xmp",
        }:
            for ancestor, *_ in reversed(self.parents):
                if ancestor == "p":
                    self.handle_endtag("p")
                    break
                if ancestor in {
                    "applet",
                    "caption",
                    "html",
                    "table",
                    "td",
                    "th",
                    "marquee",
                    "object",
                    "template",
                    "button",
                }:
                    break
        # Browsers keep the first value of duplicate HTML attributes.
        attrs = dict(reversed(pairs))
        if self.standalone and tag in {"a", "area"}:
            href = (attrs.get("href") or "").strip()
            if (
                href
                and not href.startswith("#")
                and urlsplit(href).scheme.lower()
                not in {"https", "http", "mailto", "tel", "data", "blob"}
            ):
                raise ValueError("Use in-document navigation instead of linking to a sibling file")
        if tag == "template":
            host = self.parents[-1][0] if self.parents else ""
            valid_host = host in self.SHADOW_HOSTS or (
                "-" in host and host not in self.RESERVED_CUSTOM_NAMES
            )
            depth = len(self.parents)
            if (
                valid_host
                and depth not in self.shadow_hosts
                and (attrs.get("shadowrootmode") or "").lower() in {"open", "closed"}
            ):
                self.shadow_hosts.add(depth)
                self.parents.append((tag, None, False, None))
            else:
                self.template_depth = 1
            return
        if tag == "base" and "href" in attrs:
            raise ValueError("Use page-relative URLs instead of <base href> in the offline site")
        keys = []
        container, parent_picture, parent_src, parent_sources = (
            self.parents[-1] if self.parents else (None, None, False, None)
        )
        picture = Picture() if tag == "picture" else parent_picture
        player_sources = NativeSources() if tag in {"audio", "video"} else None
        group = player_sources or picture
        if group is None and tag == "img":
            group = NativeSources()
        if tag == "source" and parent_sources is not None:
            group = parent_sources
        if group is not None and tag in {"picture", "audio", "video", "source", "img"}:
            selection_attrs = ("src", "srcset", "type", "media", "sizes", "width", "height")
            group.source_sequence.append(
                {"tag": tag, **{k: attrs[k] or "" for k in selection_attrs if k in attrs}}
            )
        if tag not in self.VOID_ELEMENTS:
            self.parents.append(
                (tag, picture if tag == "picture" else None, "src" in attrs, player_sources)
            )
        srcset = False
        candidates = []
        if tag in {"img", "source"}:
            fallback = attrs.get("src") if tag == "img" else None
            candidates, srcset = image_candidates(attrs.get("srcset") or "", fallback)
        if tag == "link" and "preload" in (attrs.get("rel") or "").lower().split():
            candidates, _ = image_candidates(attrs.get("imagesrcset") or "")
        self.urls.extend(
            (url, "media" if tag in {"img", "source"} else "asset") for url in candidates
        )
        responsive = []
        owner_picture = None
        if player_sources is not None:
            if attrs.get("src"):
                player_sources.candidates.append((attrs["src"], True))
            responsive = player_sources.candidates
        elif tag == "source" and parent_sources is not None and not parent_src and attrs.get("src"):
            parent_sources.candidates.append(
                (attrs["src"], (attrs.get("media") or "").strip().lower() in {"", "all"})
            )
        elif tag == "picture":
            owner_picture = picture
            responsive = picture.candidates
        elif container == "picture" and not picture.has_image and tag == "source":
            if not picture.unconditional_source:
                picture.before_image.extend(candidates)
                if candidates and (attrs.get("media") or "").strip().lower() in {"", "all"}:
                    picture.all_viewport_source = True
                    picture.unconditional_source = not (attrs.get("type") or "").strip()
            owner_picture = picture
            responsive = candidates
        elif container == "picture" and not picture.has_image and tag == "img":
            picture.has_image = True
            picture.fallback = attrs.get("src") or ""
            picture.fallback_candidates = candidates
            owner_picture = picture
            picture.candidates.extend(picture.before_image)
            if not picture.unconditional_source:
                picture.candidates.extend(candidates)
            if picture.before_image or srcset:
                responsive = picture.candidates
        elif tag == "img" and srcset:
            responsive = candidates
        if tag in {
            "img",
            "source",
            "audio",
            "video",
            "track",
            "script",
            "iframe",
            "input",
            "embed",
        }:
            keys.append("src")
        if tag == "iframe" and "srcdoc" in attrs:
            self.frame_documents.append(attrs["srcdoc"] or "")
            if not self.check_frame_fallbacks:
                keys.remove("src")
        if tag == "object":
            keys.append("data")
        if tag in {"use", "image", "feimage", "script"} and any(
            parent[0] == "svg" for parent in self.parents
        ):
            keys.append("href" if "href" in attrs else "xlink:href")
        if tag == "video":
            keys.append("poster")
        if tag == "link" and set((attrs.get("rel") or "").lower().split()) & {
            "stylesheet",
            "icon",
            "preload",
            "modulepreload",
            "manifest",
        }:
            keys.append("href")
        for key in keys:
            url = attrs.get(key)
            if not url:
                continue
            if (
                tag == "iframe"
                and key == "src"
                and re.fullmatch(r"(?i:about):blank", url.strip(URL_PADDING))
            ):
                continue
            kind = "document" if tag == "iframe" else "asset"
            if tag in {"img", "video", "audio", "source", "track", "image", "feimage"}:
                kind = "media"
            self.urls.append((url, kind))
        media_keys = keys if tag in {"img", "video", "audio", "source", "track"} else ()
        if tag == "source" and (container not in {"audio", "video"} or parent_src):
            media_keys = ()
        for slot in (attrs.get("data-media-slot") or "").split():
            playback = tag in {"audio", "video"} or (
                tag == "source" and container in {"audio", "video"} and not parent_src
            )
            if tag == "source" and container == "picture" and picture.has_image:
                raise ValueError(f"{slot}: picture source must precede its img")
            self.placements.append(
                (
                    slot,
                    playback,
                    tag,
                    responsive,
                    owner_picture,
                    group.source_sequence if group is not None else [],
                    {key: attrs[key] for key in media_keys if attrs.get(key)},
                )
            )

    def handle_endtag(self, tag):
        if self.template_depth:
            if tag == "template":
                self.template_depth -= 1
            return
        for index in range(len(self.parents) - 1, -1, -1):
            if self.parents[index][0] == tag:
                del self.parents[index:]
                self.shadow_hosts = {depth for depth in self.shadow_hosts if depth <= index}
                break


# Map HTML declarations to Python decoders using the WHATWG encoding labels
# (encoding.spec.whatwg.org/encodings.json). A byte-order mark takes precedence.
HTML_ENCODINGS = {
    label: codec
    for codec, labels in {
        "utf-8": "unicode-1-1-utf-8 unicode11utf8 unicode20utf8 utf-8 utf8 x-unicode20utf8 unicodefffe utf-16be csunicode iso-10646-ucs-2 ucs-2 unicode unicodefeff utf-16 utf-16le",
        "ibm866": "866 cp866 csibm866 ibm866",
        "iso-8859-2": "csisolatin2 iso-8859-2 iso-ir-101 iso8859-2 iso88592 iso_8859-2 iso_8859-2:1987 l2 latin2",
        "iso-8859-3": "csisolatin3 iso-8859-3 iso-ir-109 iso8859-3 iso88593 iso_8859-3 iso_8859-3:1988 l3 latin3",
        "iso-8859-4": "csisolatin4 iso-8859-4 iso-ir-110 iso8859-4 iso88594 iso_8859-4 iso_8859-4:1988 l4 latin4",
        "iso-8859-5": "csisolatincyrillic cyrillic iso-8859-5 iso-ir-144 iso8859-5 iso88595 iso_8859-5 iso_8859-5:1988",
        "iso-8859-6": "arabic asmo-708 csiso88596e csiso88596i csisolatinarabic ecma-114 iso-8859-6 iso-8859-6-e iso-8859-6-i iso-ir-127 iso8859-6 iso88596 iso_8859-6 iso_8859-6:1987",
        "iso-8859-7": "csisolatingreek ecma-118 elot_928 greek greek8 iso-8859-7 iso-ir-126 iso8859-7 iso88597 iso_8859-7 iso_8859-7:1987 sun_eu_greek",
        "iso-8859-8": "csiso88598e csisolatinhebrew hebrew iso-8859-8 iso-8859-8-e iso-ir-138 iso8859-8 iso88598 iso_8859-8 iso_8859-8:1988 visual",
        "iso8859-8": "csiso88598i iso-8859-8-i logical",
        "iso-8859-10": "csisolatin6 iso-8859-10 iso-ir-157 iso8859-10 iso885910 l6 latin6",
        "iso-8859-13": "iso-8859-13 iso8859-13 iso885913",
        "iso-8859-14": "iso-8859-14 iso8859-14 iso885914",
        "iso-8859-15": "csisolatin9 iso-8859-15 iso8859-15 iso885915 iso_8859-15 l9",
        "iso-8859-16": "iso-8859-16",
        "koi8-r": "cskoi8r koi koi8 koi8-r koi8_r",
        "koi8-u": "koi8-ru koi8-u",
        "mac_roman": "csmacintosh mac macintosh x-mac-roman",
        "cp874": "dos-874 iso-8859-11 iso8859-11 iso885911 tis-620 windows-874",
        "cp1250": "cp1250 windows-1250 x-cp1250",
        "cp1251": "cp1251 windows-1251 x-cp1251",
        "cp1252": "ansi_x3.4-1968 ascii cp1252 cp819 csisolatin1 ibm819 iso-8859-1 iso-ir-100 iso8859-1 iso88591 iso_8859-1 iso_8859-1:1987 l1 latin1 us-ascii windows-1252 x-cp1252 x-user-defined",
        "cp1253": "cp1253 windows-1253 x-cp1253",
        "cp1254": "cp1254 csisolatin5 iso-8859-9 iso-ir-148 iso8859-9 iso88599 iso_8859-9 iso_8859-9:1989 l5 latin5 windows-1254 x-cp1254",
        "cp1255": "cp1255 windows-1255 x-cp1255",
        "cp1256": "cp1256 windows-1256 x-cp1256",
        "cp1257": "cp1257 windows-1257 x-cp1257",
        "cp1258": "cp1258 windows-1258 x-cp1258",
        "mac_cyrillic": "x-mac-cyrillic x-mac-ukrainian",
        "gb18030": "chinese csgb2312 csiso58gb231280 gb2312 gb_2312 gb_2312-80 gbk iso-ir-58 x-gbk gb18030",
        "big5hkscs": "big5 big5-hkscs cn-big5 csbig5 x-x-big5",
        "euc-jp": "cseucpkdfmtjapanese euc-jp x-euc-jp",
        "iso-2022-jp": "csiso2022jp iso-2022-jp",
        "cp932": "csshiftjis ms932 ms_kanji shift-jis shift_jis sjis windows-31j x-sjis",
        "cp949": "cseuckr csksc56011987 euc-kr iso-ir-149 korean ks_c_5601-1987 ks_c_5601-1989 ksc5601 ksc_5601 windows-949",
        "replacement": "csiso2022kr hz-gb-2312 iso-2022-cn iso-2022-cn-ext iso-2022-kr replacement",
    }.items()
    for label in labels.split()
}


class EncodingDeclaration(HTMLParser):
    encoding = None

    def handle_starttag(self, tag, pairs):
        if tag != "meta" or self.encoding is not None:
            return
        attrs = dict(reversed(pairs))
        label = attrs.get("charset")
        if label is None and (attrs.get("http-equiv") or "").lower() == "content-type":
            content = attrs.get("content") or ""
            match = re.search(
                r"""\bcharset\s*=\s*(?:"([^"]+)"|'([^']+)'|([^\s;]+))""", content, re.I
            )
            if match:
                label = next(value for value in match.groups() if value is not None)
        self.encoding = HTML_ENCODINGS.get((label or "").strip().lower())


def web_gb18030_error(error):
    # Python handles multi-byte characters; the Web decoder additionally maps a lone 0x80 to EURO SIGN.
    if error.object[error.start] == 0x80:
        return "\u20ac", error.start + 1
    return codecs.replace_errors(error)


def decode_html(data):
    if data.startswith(codecs.BOM_UTF8):
        return data.decode("utf-8-sig", errors="replace")
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        return data.decode("utf-16", errors="replace")
    declaration = EncodingDeclaration()
    declaration.feed(data[:1024].decode("latin-1"))
    if declaration.encoding == "replacement":
        return "\ufffd"
    if declaration.encoding == "gb18030":
        codecs.register_error("pixverse_web_gb18030", web_gb18030_error)
        return data.decode("gb18030", errors="pixverse_web_gb18030")
    if declaration.encoding:
        return data.decode(declaration.encoding, errors="replace")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


def html_resources(markup, check_frame_fallbacks, standalone=False):
    # Each srcdoc is a separate document with the parent's base URL. Check its
    # static dependencies without treating its scoped markers as parent elements.
    pending = [markup]
    page = None
    while pending:
        document = pending.pop().replace("\r\n", "\n").replace("\r", "\n")
        parser = LocalResources(check_frame_fallbacks, standalone)
        parser.feed(
            NAMED_REFERENCE.sub(protect_ambiguous_reference, document)
            if "&" in document
            else document
        )
        parser.close()
        if page is None:
            page = parser
        else:
            if parser.placements:
                slot = parser.placements[0][0]
                raise ValueError(
                    f"{slot}: save the iframe srcdoc content as a separate HTML file "
                    "and register the placement on that page"
                )
            page.urls.extend(parser.urls)
        pending.extend(parser.frame_documents)
    return page


def verify_html(files, launch_mode="file", check_frame_fallbacks=False):
    if launch_mode not in {"file", "http"}:
        raise ValueError("Static website launch mode must be file or http")
    placements = {}
    for name, source in files.items():
        if source.suffix.lower() not in {".html", ".htm"}:
            continue
        raw = source.read_bytes()
        parser = html_resources(decode_html(raw), check_frame_fallbacks)
        declaration = EncodingDeclaration()
        declaration.feed(raw[:1024].decode("latin-1"))
        if not declaration.encoding and not raw.startswith(
            (codecs.BOM_UTF8, codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)
        ):
            alternate = html_resources(
                raw.decode("cp1252", errors="replace"), check_frame_fallbacks
            )
            if parser.urls != alternate.urls:
                raise ValueError(
                    f"{name}: declare the HTML charset before using encoding-dependent resource URLs"
                )
        local = {}
        for url, resource_kind in parser.urls:
            clean_url = url.strip(URL_PADDING).replace("\t", "").replace("\r", "").replace("\n", "")
            parts = urlsplit(clean_url)
            if parts.scheme in {"http", "https", "data", "blob"} or (
                not parts.scheme and parts.netloc
            ):
                continue  # Live requests and computed assets need the offline browser check.
            if parts.scheme:
                raise ValueError(f"{name}: resource needs a portable relative path: {url}")
            if re.search(r"%2f|%5c", parts.path, re.I):
                raise ValueError(f"{name}: encoded path separator in resource URL: {url}")
            path = unquote(parts.path)
            if not path:
                continue
            directory = path.endswith("/") or path.rsplit("/", 1)[-1] in {".", ".."}
            if directory and (launch_mode == "file" or resource_kind != "document"):
                raise ValueError(f"{name}: resource URL identifies a directory: {url}")
            relative = posixpath.normpath(posixpath.join(posixpath.dirname(name), path))
            if relative == ".." or relative.startswith(("../", "/")) or "\\" in path:
                raise ValueError(f"{name}: resource needs a portable relative path: {url}")
            if (
                launch_mode == "http"
                and resource_kind == "document"
                and (directory or relative not in files)
            ):
                for index in ("index.html", "index.htm"):
                    member = posixpath.normpath(posixpath.join(relative, index))
                    if member in files:
                        relative = member
                        break
                else:
                    raise ValueError(f"{name}: missing referenced file: {url}")
            if relative not in files:
                raise ValueError(f"{name}: missing referenced file: {url}")
            local[url] = relative
        for slot, playback, tag, candidates, picture, sequence, attrs in parser.placements:
            player_order = []
            if tag in {"audio", "video"}:
                player_order = [(local.get(url), all_widths) for url, all_widths in candidates]
                candidates = [url for url, _ in candidates]
            if picture is not None and not picture.has_image:
                raise ValueError(f"{name}: {slot} requires an img child in its picture")
            placements.setdefault((name, slot), []).append(
                {
                    "playback": playback,
                    "tag": tag,
                    "picture_fallback": local.get(picture.fallback)
                    if picture is not None
                    and picture.all_viewport_source
                    and local.get(picture.fallback)
                    in {local.get(url) for url in picture.fallback_candidates}
                    and tag in {"picture", "img"}
                    else None,
                    # A non-file candidate still changes what the browser can select.
                    "candidates": {local.get(url) for url in candidates},
                    "player_order": player_order,
                    "source_sequence": sequence,
                    **{key: local.get(url) for key, url in attrs.items()},
                }
            )
    return placements


def verify_placement(asset, files, placements, current_rules, check_playback=False):
    slot, path = asset["slot"], asset["path"]
    for key in ("page", "purpose", "art_direction"):
        if not isinstance(asset.get(key), str) or not asset[key].strip():
            raise ValueError(f"{slot}: missing placement {key}")
    page = asset["page"]
    if page not in files or files[page].suffix.lower() not in {".htm", ".html"}:
        raise ValueError(f"{slot}: unknown HTML page: {page}")
    binding = asset.get("binding")
    elements = placements.get((page, slot), [])
    if "compatibility_for" in asset:
        target = asset["compatibility_for"]
        if not (
            isinstance(target, str)
            and target.strip()
            and len(elements) == 1
            and (
                (elements[0]["tag"] in {"audio", "video"} and path in elements[0]["candidates"])
                or elements[0]["picture_fallback"] == path
            )
        ):
            raise ValueError(
                f"{slot}: compatibility variant needs a named target and a declared player source or picture fallback"
            )
        return
    if "browser_checks" in asset and not isinstance(asset["browser_checks"], list):
        raise ValueError(f"{slot}: browser_checks must be an array")
    if (
        current_rules
        and binding == "src"
        and any(el["tag"] in {"img", "picture", "source"} and el["candidates"] for el in elements)
    ):
        raise ValueError(f"{slot}: use a browser binding for responsive image selection")
    native_playback = any(el["playback"] for el in elements)
    kind = asset.get("media_kind")
    if "media_kind" in asset and (
        not isinstance(kind, str) or kind not in {"image", "audio", "video"}
    ):
        raise ValueError(f"{slot}: media_kind must be image, audio or video")
    scripted_owner = binding == "browser" and not any(
        el["tag"] in {"img", "picture", "source", "audio", "video"} for el in elements
    )
    if check_playback and scripted_owner and kind is None:
        raise ValueError(f"{slot}: declare media_kind for a scripted media placement")
    time_based_file = files[path].suffix.lower() in {
        ".mp3",
        ".wav",
        ".ogg",
        ".oga",
        ".opus",
        ".m4a",
        ".aac",
        ".flac",
        ".mp4",
        ".m4v",
        ".mov",
        ".webm",
        ".ogv",
        ".avi",
    }
    if binding == "browser" and kind == "image" and time_based_file:
        raise ValueError(f"{slot}: media_kind image conflicts with an audio/video file")
    needs_playback = native_playback or kind in {"audio", "video"} or time_based_file
    dynamic = binding == "browser" or (binding == "src" and native_playback)
    if current_rules and dynamic and "required_browser_checks" not in asset:
        raise ValueError(f"{slot}: missing planned browser cases for {path}")
    if binding == "browser" or "required_browser_checks" in asset:
        checks = asset.get("browser_checks")
        if isinstance(checks, list) and any(not isinstance(check, dict) for check in checks):
            raise ValueError(f"{slot}: browser_checks entries must be objects")
        observations = [
            check
            for check in (checks if isinstance(checks, list) else [])
            if isinstance(check, dict)
            and check.get("path") == path
            and check.get("slot") == slot
            and check.get("page") == page
            and all(
                isinstance(check.get(key), str) and check[key].strip()
                for key in ("viewport", "state", "observation")
            )
        ]
        observed = {
            (
                check.get("target") if isinstance(check.get("target"), str) else None,
                check["viewport"],
                check["state"],
            )
            for check in observations
        }
        if not observed:
            raise ValueError(f"{slot}: missing browser observation for {path}")
        if "required_browser_checks" in asset:
            required = asset["required_browser_checks"]
            if not isinstance(required, list) or not required:
                raise ValueError(f"{slot}: expected at least one planned browser case")
            observed_states = {(width, state) for _, width, state in observed}
            for case in required:
                if not isinstance(case, dict) or not all(
                    isinstance(case.get(key), str) and case[key].strip()
                    for key in ("viewport", "state")
                ):
                    raise ValueError(f"{slot}: invalid planned browser case")
                pair = (case["viewport"], case["state"])
                if "target" in case:
                    target = case["target"]
                    if not isinstance(target, str) or not target.strip():
                        raise ValueError(f"{slot}: invalid planned browser target")
                    matched = (target, *pair) in observed
                else:
                    matched = pair in observed_states
                if not matched:
                    raise ValueError(f"{slot}: missing browser case {pair} for {path}")
                if check_playback and dynamic and (needs_playback or "expected_playback" in case):
                    if not native_playback and "expected_playback" not in case:
                        raise ValueError(
                            f"{slot}: scripted playback needs expected_playback for {pair}"
                        )
                    expected, start = playback_expectation(case)
                    if not any(
                        (check["viewport"], check["state"]) == pair
                        and ("target" not in case or check.get("target") == case["target"])
                        and playback_observed(check, expected, start)
                        for check in observations
                    ):
                        raise ValueError(f"{slot}: missing actual playback evidence for {pair}")
    if binding == "src" and len(elements) == 1 and elements[0]["playback"]:
        for check in asset.get("browser_checks", []):
            if (
                isinstance(check, dict)
                and "source_sequence" in check
                and check["source_sequence"] != elements[0]["source_sequence"]
            ):
                raise ValueError(f"{slot}: recheck the current source sequence")
    if binding in ("src", "poster"):
        if len(elements) != 1 or elements[0].get(binding) != path:
            raise ValueError(f"{page}: {slot} must bind {binding} to {path}")
    elif binding == "browser":
        if len(elements) != 1:
            raise ValueError(f"{page}: {slot} needs one marked owner for its browser binding")
    else:
        raise ValueError(f"{slot}: expected src, poster or browser binding")


def verify_source(slot, asset):
    source = asset.get("source")
    if not isinstance(source, str) or not source.strip() or not asset.get("sha256"):
        raise ValueError(f"{slot}: record the actual source and file SHA-256")
    if source == "pixverse" and not any(
        isinstance(asset.get(key), str) and asset[key].strip() for key in ("task_id", "asset_id")
    ):
        raise ValueError(f"{slot}: record the PixVerse source and returned task_id or asset_id")


def verify_section_media(plan, assets):
    if not isinstance(plan, dict) or not plan:
        raise ValueError(
            "Record the section_media plan, including reasons for native-only sections"
        )
    decisions = {}
    for section, row in plan.items():
        if not section.strip() or not isinstance(row, dict):
            raise ValueError("Each section_media entry needs a named section and a decision")
        reason = row.get("reason")
        if (
            not isinstance(reason, str)
            or not reason.strip()
            or not isinstance(row.get("slots"), dict)
        ):
            raise ValueError(f"{section}: include a design reason and a slots object")
        for slot, decision in row["slots"].items():
            if not slot.strip() or slot in decisions or decision not in ("pixverse", "reuse"):
                raise ValueError(f"{section}: invalid or duplicate source decision for {slot!r}")
            decisions[slot] = decision
    if set(decisions) != {asset["slot"] for asset in assets}:
        raise ValueError("Delivered media slots do not match the section_media plan")
    for asset in assets:
        slot = asset["slot"]
        source = asset.get("source")
        if decisions[slot] == "reuse" and source == "pixverse":
            raise ValueError(
                f"{slot}: identify the original file or project version used for reuse"
            )
        verify_source(slot, asset)
        if decisions[slot] == "pixverse" and source != "pixverse":
            raise ValueError(f"{slot}: record the PixVerse source and returned task_id or asset_id")


def placement_files(asset, version):
    if "compatibility_for" in asset:
        raise ValueError("Only an alternate format can be marked for compatibility")
    yield asset
    if "variants" not in asset:
        return
    variants = asset["variants"]
    if version != 3 or asset.get("binding") != "browser" or not isinstance(variants, list):
        raise ValueError("Media variants require a schema 3 browser placement and an array")
    # Share the HTML owner, while each rendition supplies its own provenance and observations.
    owner = {key: asset.get(key) for key in ("slot", "page", "binding", "purpose", "art_direction")}
    if "media_kind" in asset:
        owner["media_kind"] = asset["media_kind"]
    for variant in variants:
        if not isinstance(variant, dict):
            raise ValueError("Each media variant must be an object")
        yield {**variant, **owner}


def playback_expectation(case):
    defaults = {
        "pause": "paused",
        "paused": "paused",
        "end": "ended",
        "ended": "ended",
        "load": "ready",
        "ready": "ready",
    }
    expected = case.get("expected_playback", defaults.get(case["state"].lower(), "playing"))
    if expected not in ("playing", "paused", "ended", "ready"):
        raise ValueError(f"Unknown expected playback state: {expected!r}")
    start = case.get("start_seconds", 0) if expected == "ready" else 0
    if type(start) not in (float, int) or not 0 <= start < float("inf"):
        raise ValueError("A planned start_seconds must be a finite nonnegative number")
    return expected, start


def playback_observed(check, expected, start):
    if expected == "playing":
        times = check.get("playback_seconds")
        return (
            isinstance(times, list)
            and len(times) == 2
            and all(type(t) in (int, float) for t in times)
            and 0 <= times[0] < times[1] < float("inf")
        )
    if expected == "paused":
        return check.get("paused") is True and check.get("ended") is False
    if expected == "ended":
        return check.get("ended") is True
    if expected == "ready":
        return (
            type(check.get("ready_state")) is int
            and 2 <= check["ready_state"] <= 4
            and check.get("paused") is True
            and check.get("ended") is False
            and type(check.get("played_range_count")) is int
            and check["played_range_count"] == 0
            and type(check.get("current_time")) in (float, int)
            and check["current_time"] == start
        )
    return expected is None


def verify_target_coverage(targets, resources, playback):
    """An untested compatibility format must be unused on every supported target."""
    if not isinstance(targets, list) or not targets:
        raise ValueError("Plan supported_targets before exempting a compatibility rendition")
    planned = [
        case
        for row in resources
        if "compatibility_for" not in row
        for case in row["required_browser_checks"]
    ]
    matrix = set()
    for target in targets:
        if not isinstance(target, dict) or not all(
            isinstance(target.get(k), str) and target[k].strip() for k in ("target", "viewport")
        ):
            raise ValueError("Each supported browser/device target needs a name and viewport")
        matrix.add((target["target"], target["viewport"]))
    supported_names = {name.strip().casefold() for name, _ in matrix}
    if any(
        row.get("compatibility_for", "").strip().casefold() in supported_names for row in resources
    ):
        raise ValueError("A compatibility target must be outside supported_targets")
    for case in planned:
        if (
            not isinstance(case, dict)
            or not all(
                isinstance(case.get(key), str) and case[key].strip()
                for key in ("viewport", "state")
            )
            or not any(
                case["viewport"] == viewport and case.get("target", name) == name
                for name, viewport in matrix
            )
        ):
            raise ValueError("Planned browser case does not match supported_targets")
    required = {}
    for name, viewport in sorted(matrix):
        cases = [
            case
            for case in planned
            if case["viewport"] == viewport and case.get("target", name) == name
        ]
        if not cases:
            raise ValueError(
                f"Plan the applicable states for supported target {name} at {viewport}"
            )
        for case in cases:
            key = name, viewport, case["state"]
            expected, start = playback_expectation(case) if playback else (None, 0)
            if key in required and required[key] != (expected, start):
                raise ValueError(f"Conflicting expected playback for {key}")
            required[key] = expected, start
    covered = set()
    for row in resources:
        if "compatibility_for" in row:
            continue
        for check in row.get("browser_checks", []):
            if not isinstance(check, dict) or not all(
                check.get(key) == row[key] for key in ("path", "slot", "page")
            ):
                continue
            if not all(
                isinstance(check.get(key), str) and check[key].strip()
                for key in ("target", "viewport", "state", "observation")
            ):
                continue
            key = check["target"], check["viewport"], check["state"]
            if key not in required:
                continue
            expected, start = required[key]
            if not playback_observed(check, expected, start):
                continue
            covered.add(key)
    if required.keys() - covered:
        raise ValueError(
            f"Missing supported target observations for compatibility fallback: {sorted(required.keys() - covered)}"
        )


def read_ledger(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("assets"), list):
        raise ValueError("Expected an object with an assets array")
    version = data.get("schema_version", 1)
    if type(version) is not int or version not in (1, 2, 3):
        raise ValueError("Expected schema_version 1, 2 or 3")
    return data


def media_hashes(manifest, files, placements, require_placements, new_site, parent_manifest):
    data = read_ledger(manifest)
    version = data.get("schema_version", 1)
    previous = {}
    if parent_manifest is not None:
        if new_site or parent_manifest.resolve() == manifest.resolve():
            raise ValueError("Use a separate verified parent ledger for revisions only")
        parent = read_ledger(parent_manifest)
        if version < parent.get("schema_version", 1):
            raise ValueError("Retain the parent schema_version")
        if "section_media" in parent and "section_media" not in data:
            raise ValueError("Retain the parent section_media plan")
        if parent.get("schema_version") == data.get("schema_version") and parent.get(
            "supported_targets"
        ) == data.get("supported_targets"):
            for row in parent["assets"]:
                if (
                    not isinstance(row, dict)
                    or not isinstance(row.get("slot"), str)
                    or row["slot"] in previous
                ):
                    raise ValueError("Invalid or duplicate slot in the parent ledger")
                previous[row["slot"]] = row
        require_placements = True
    slots = set()
    expected = {}
    delivery_urls = {}
    entries = set()
    assigned = set()
    if (require_placements or placements) and version == 1:
        raise ValueError("Use a placement ledger (schema_version 2 or 3)")
    if new_site and version != 3:
        raise ValueError("Use schema_version 3 and a section_media plan for new sites")
    for asset in data["assets"]:
        if not isinstance(asset, dict):
            raise ValueError("Each media entry must be an object")
        slot = asset.get("slot")
        if not isinstance(slot, str) or not slot.strip() or slot in slots:
            raise ValueError(f"Missing or duplicate media slot: {slot!r}")
        slots.add(slot)
        changed = previous.get(slot) != asset
        strict = new_site or (require_placements and changed)
        renditions = set()
        compatibility = set()
        resources = list(placement_files(asset, version))
        for resource in resources:
            path = resource.get("path")
            if not isinstance(path, str) or path not in files or not files[path].stat().st_size:
                raise ValueError(f"{slot}: missing, empty, or non-relative media file: {path!r}")
            if path in renditions:
                raise ValueError(f"{slot}: duplicate rendition {path}")
            renditions.add(path)
            if "compatibility_for" in resource:
                compatibility.add(path)
            url = resource.get("delivery_url")
            if "delivery_url" in resource:
                if resource.get("source") != "pixverse" or not is_production_media_url(url):
                    raise ValueError(f"{slot}: expected a PixVerse production media URL")
                verify_source(slot, resource)
            if path in delivery_urls and delivery_urls[path] != url:
                raise ValueError(f"{slot}: conflicting delivery URLs for {path}")
            delivery_urls[path] = url
            if version == 3:
                verify_source(slot, resource)
            if version >= 2:
                owners = (
                    placements.get((resource["page"], slot), [])
                    if isinstance(resource.get("page"), str)
                    else []
                )
                responsive_revision = require_placements and any(
                    owner["candidates"] and owner["tag"] in {"img", "picture", "source"}
                    for owner in owners
                )
                verify_placement(
                    resource,
                    files,
                    placements,
                    version == 3 or strict or responsive_revision,
                    check_playback=strict,
                )
                entries.add((resource["page"], slot))
            if "sha256" in resource:
                checksum = resource["sha256"]
                if not isinstance(checksum, str) or len(checksum) != 64:
                    raise ValueError(f"{slot}: invalid SHA-256")
                checksum = checksum.lower()
                if path in expected and expected[path] != checksum:
                    raise ValueError(f"{slot}: conflicting SHA-256 for reused file")
                expected[path] = checksum
        assigned.update(renditions)
        if new_site or require_placements:
            owner = placements[(asset["page"], slot)][0]
            if owner["tag"] == "source":
                # Older single-source players can bind directly to their only child.
                # A source in a picture or a multi-source player represents only one choice.
                player_sources = [
                    item
                    for item in owner["source_sequence"]
                    if item["tag"] == "source" and item.get("src")
                ]
                if not (
                    asset.get("binding") == "src"
                    and owner["playback"]
                    and owner.get("src")
                    and len(player_sources) == 1
                ):
                    raise ValueError(
                        f"{slot}: mark the picture, its img, or the audio/video player"
                    )
        if version == 2 and asset.get("binding") == "browser":
            owner = placements[(asset["page"], slot)][0]
            if (
                owner["tag"] == "img"
                and not owner["candidates"]
                and "src" in owner
                and owner["src"] not in renditions
            ):
                raise ValueError(f"{slot}: image source differs from the registered rendition")
            if (
                owner["candidates"]
                and owner["tag"] in {"img", "picture", "source", "audio", "video"}
                and not (owner["candidates"] & renditions)
            ):
                raise ValueError(f"{slot}: registered media is absent from the current candidates")
            selection_changed = any(
                "source_sequence" in check and check["source_sequence"] != owner["source_sequence"]
                for check in asset["browser_checks"]
                if isinstance(check, dict)
            )
            sequence_verified = all(
                check.get("source_sequence") == owner["source_sequence"]
                for check in asset["browser_checks"]
            )
            if (
                require_placements
                and owner["candidates"] - renditions
                and (strict or not sequence_verified)
            ):
                raise ValueError(f"{slot}: migrate multiple HTML candidates to schema_version 3")
            if selection_changed:
                raise ValueError(f"{slot}: recheck the changed source sequence")
            if require_placements and owner["candidates"] and not sequence_verified:
                raise ValueError(
                    f"{slot}: recheck the current source sequence before reusing evidence"
                )
        if version == 3 and asset.get("binding") == "browser":
            owner = placements[(asset["page"], slot)][0]
            for resource in resources:
                if "compatibility_for" in resource:
                    continue
                for check in resource.get("browser_checks", []):
                    if (
                        isinstance(check, dict)
                        and "source_sequence" in check
                        and check["source_sequence"] != owner["source_sequence"]
                    ):
                        raise ValueError(f"{slot}: recheck the current source sequence")
            candidates = owner["candidates"]
            reached_fallback = False
            covered_all_widths = False
            for path, all_widths in owner["player_order"]:
                if path in compatibility:
                    if not covered_all_widths:
                        raise ValueError(
                            f"{slot}: place untested player formats after supported sources covering all viewports or verify their playback"
                        )
                    reached_fallback = True
                elif reached_fallback:
                    raise ValueError(
                        f"{slot}: place untested player formats after supported sources or verify their playback"
                    )
                elif path in renditions and all_widths:
                    covered_all_widths = True
            if compatibility:
                if strict or ((changed or require_placements) and "supported_targets" in data):
                    verify_target_coverage(
                        data.get("supported_targets"), resources, owner["playback"]
                    )
                # Historical copy-only ledgers can still be reissued. In a media revision,
                # an observed fallback exemption belongs to the exact native selection rules.
                if new_site or require_placements:
                    for resource in resources:
                        if "compatibility_for" in resource:
                            continue
                        for observation in resource["browser_checks"]:
                            if (
                                not isinstance(observation, dict)
                                or observation.get("source_sequence") != owner["source_sequence"]
                            ):
                                raise ValueError(
                                    f"{slot}: recheck compatibility selection against the current source sequence"
                                )
            if not candidates and owner["tag"] == "img" and "src" in owner:
                candidates = {owner["src"]}
            selection = asset.get("selection")
            if owner["tag"] in {"audio", "video"} and strict and selection is None:
                raise ValueError(f"{slot}: declare html or runtime selection for this player")
            if (
                strict
                and selection is None
                and (
                    len(renditions) > 1
                    or (owner["tag"] in {"img", "picture", "source"} and candidates)
                )
            ):
                raise ValueError(
                    f"{slot}: declare html or runtime selection for a new or changed responsive placement"
                )
            if selection not in (None, "html", "runtime"):
                raise ValueError(f"{slot}: unknown rendition selection: {selection!r}")
            # Older responsive ledgers omit the selection method. An image owner
            # with several files must still declare candidates, unless JS selects them.
            legacy_image = (
                selection is None
                and len(renditions) > 1
                and owner["tag"] in {"img", "picture", "source"}
            )
            if selection == "runtime":
                mismatch = not candidates.issubset(renditions)
            else:
                mismatch = (selection == "html" or candidates or legacy_image) and renditions - (
                    compatibility - candidates
                ) != candidates
            if mismatch:
                raise ValueError(
                    f"{slot}: responsive HTML candidates differ from the registered renditions"
                )
            if (new_site or require_placements) and (selection == "html" or candidates):
                for resource in resources:
                    if "compatibility_for" in resource:
                        continue
                    for check in resource["browser_checks"]:
                        if check.get("source_sequence") != owner["source_sequence"]:
                            raise ValueError(
                                f"{slot}: record the current source sequence in every browser observation"
                            )
    if placements.keys() - entries:
        raise ValueError(
            f"HTML slots missing from media ledger: {sorted(placements.keys() - entries)}"
        )
    if version >= 2:
        planned = data.get("planned_slots")
        if not isinstance(planned, list) or not all(isinstance(slot, str) for slot in planned):
            raise ValueError("Include the planned_slots from the design brief")
        if len(planned) != len(slots) or set(planned) != slots:
            raise ValueError("Media ledger slots do not match planned_slots from the design brief")
        media_files = {name for name in files if name.startswith("media/")}
        unused = media_files - assigned
        if unused:
            raise ValueError(f"Unassigned site media: {sorted(unused)}")
    if new_site or "section_media" in data:
        verify_section_media(data.get("section_media"), data["assets"])
    return expected, len(slots), {path: url for path, url in delivery_urls.items() if url}


def publish_archive(staged, output):
    if os.name == "nt":
        # Windows rename fails when the destination already exists.
        os.rename(staged, output)
        return
    try:
        os.link(staged, output)
        return
    except OSError as error:
        if error.errno not in {errno.EPERM, errno.ENOSYS, errno.ENOTSUP, errno.EOPNOTSUPP}:
            raise
        # Some removable volumes support exclusive rename but not hard links.
        import ctypes

        libc = ctypes.CDLL(None, use_errno=True)
        src, dst = os.fsencode(staged), os.fsencode(output)
        if sys.platform == "darwin" and hasattr(libc, "renamex_np"):
            result = libc.renamex_np(src, dst, 4)  # RENAME_EXCL
        elif sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
            result = libc.renameat2(-100, src, -100, dst, 1)  # AT_FDCWD, RENAME_NOREPLACE
        else:
            raise
        if result:
            code = ctypes.get_errno()
            raise OSError(code, os.strerror(code), output)


# Keep input paths private. A marker can appear in HTML, inline CSS or a JS string.
ASSET_MARKER = re.compile(r"\[\[asset:([^\[\]\r\n]+)\]\]")
OFFLINE_POLICY = (
    "default-src 'none'; img-src data: blob:; media-src data: blob:; font-src data:; "
    "style-src 'unsafe-inline'; script-src 'unsafe-inline'; worker-src blob:; "
    "connect-src data: blob:; object-src 'none'; base-uri 'none'; form-action 'none'"
)


def is_production_media_url(url):
    # Safe literally inside HTML attributes, CSS url() and JavaScript strings.
    origin = "https://media.pixverse.ai"
    if not isinstance(url, str) or not url.startswith(origin + "/"):
        return False
    return bool(re.fullmatch(r"(?:[A-Za-z0-9._~/+-]|%[a-fA-F0-9]{2})+", url[len(origin) + 1 :]))


def external_resource_findings(page, allow_production=False):
    for url, kind in page.urls:
        if allow_production and kind == "media" and is_production_media_url(url):
            continue
        if not url.strip().lower().startswith(("data:", "#")):
            parsed = urlsplit(url)
            # Do not echo signed URLs, query strings or embedded credentials in reports.
            location = parsed.hostname or parsed.path.rsplit("/", 1)[-1] or kind
            yield f"Embed the referenced {kind} for offline use: {location[:160]}"


def audit_html(path, accepted_sha256=None):
    """Inspect a snapshot of the current artifact without executing or publishing it."""
    if not path.is_file():
        raise ValueError("Select the current HTML file")
    content = path.read_bytes()
    checksum = hashlib.sha256(content).hexdigest()
    baseline = "unknown"
    if accepted_sha256 is not None:
        if not re.fullmatch(r"[0-9a-fA-F]{64}", accepted_sha256):
            raise ValueError("Expected a 64-digit accepted SHA-256")
        baseline = "unchanged" if accepted_sha256.lower() == checksum else "changed"
    findings = []
    slots = []
    try:
        markup = content.decode("utf-8-sig")
        if not markup.strip():
            raise ValueError("Empty HTML file")
        if "[[asset:" in markup:
            findings.append("Unresolved website asset marker")
        page = html_resources(markup, True, standalone=True)
        findings.extend(dict.fromkeys(external_resource_findings(page, allow_production=True)))
        slots = sorted({placement[0] for placement in page.placements})
    except ValueError as error:
        findings.append(str(error))
    return {
        "sha256": checksum,
        "baseline": baseline,
        "static_references": "failed" if findings else "passed",
        "marked_slots": slots,
        "findings": findings,
        "browser_checks": "unverified",
    }


def standalone_template(files):
    entry = files["index.html"]
    markup = entry.read_text(encoding="utf-8-sig")
    # Install the policy before any authored content can load resources.
    head = re.match(
        r"\s*(?:<!doctype\s+html>\s*)?(?:<html(?:\s+[^<>]*)?>\s*)?<head\s*>", markup, re.I
    )
    if head:
        insertion = head.end()
    else:
        # HTML permits an implicit head, including in a bare HTML fragment.
        prefix = re.match(r"\s*(?:<!doctype\s+html>\s*)?(?:<html(?:\s+[^<>]*)?>\s*)?", markup, re.I)
        insertion = prefix.end()
    policy = (
        '<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" '
        + f'content="{OFFLINE_POLICY}">'
    )
    if not markup.startswith(policy, insertion):
        markup = markup[:insertion] + policy + markup[insertion:]
    markers = {m[1] for m in ASSET_MARKER.finditer(markup)}
    if markers != files.keys() - {"index.html"} or "[[asset:" in ASSET_MARKER.sub("", markup):
        raise ValueError("Match each asset marker to a staged file and remove unused files")
    types = {}
    for name in markers:
        # Host MIME databases may omit .ogg or register it as application/ogg.
        mime = "audio/ogg" if name.lower().endswith(".ogg") else mimetypes.guess_type(name)[0] or ""
        if not (mime.startswith(("image/", "video/", "audio/", "font/")) or mime == "text/vtt"):
            raise ValueError(
                f"Inline code, data and notices in index.html; unsupported asset: {name}"
            )
        types[name] = mime
    # Validate resource attributes independently of the path projection used for ledger checks.
    projected = html_resources(ASSET_MARKER.sub("data:,embedded", markup), True, standalone=True)
    issue = next(external_resource_findings(projected), None)
    if issue:
        raise ValueError(issue)
    # Stable paths let existing ledger checks verify bindings and native source sequences.
    entry.write_text(ASSET_MARKER.sub(lambda m: quote(m[1], safe="/"), markup), encoding="utf-8")
    return markup, types


def write_standalone(output, markup, types, files, delivery_urls):
    if delivery_urls:
        policy = OFFLINE_POLICY
        for directive in ("img-src", "media-src", "connect-src"):
            policy = policy.replace(
                directive + " data:", directive + " https://media.pixverse.ai data:"
            )
        markup = markup.replace(OFFLINE_POLICY, policy, 1)
    offset = 0
    with output.open("wb") as stream:
        for marker in ASSET_MARKER.finditer(markup):
            name = marker[1]
            stream.write(markup[offset : marker.start()].encode("utf-8"))
            if name in delivery_urls:
                stream.write(delivery_urls[name].encode("ascii"))
                offset = marker.end()
                continue
            stream.write(f"data:{types[name]};base64,".encode("ascii"))
            with files[name].open("rb") as source:
                # Every non-final block must contain whole base64 triples.
                for chunk in iter(lambda: source.read(3 * 262144), b""):
                    stream.write(base64.b64encode(chunk))
            offset = marker.end()
        stream.write(markup[offset:].encode("utf-8"))


def package(
    root,
    manifest,
    output,
    *,
    require_placements=False,
    new_site=False,
    parent_manifest=None,
    launch_mode="file",
    check_frame_fallbacks=False,
):
    if is_link(root.lstat()):
        raise ValueError("Select a web root directory without a link or junction")
    root, manifest, output = root.resolve(), manifest.resolve(), output.absolute()
    if not root.is_dir():
        raise ValueError("The web root must be an existing directory")
    private_paths = [manifest, output.resolve()]
    if parent_manifest is not None:
        private_paths.append(parent_manifest.resolve())
    if any(root in path.parents or root == path for path in private_paths):
        raise ValueError("Keep the output and private ledger outside the web root")
    standalone = output.suffix.lower() == ".html"
    if standalone and launch_mode != "file":
        raise ValueError("A standalone HTML must work from a file URL")
    if (
        output.suffix.lower() not in {".zip", ".html"}
        or output.is_symlink()
        or output.resolve() == manifest
    ):
        raise ValueError("Select a separate output file")
    if output.exists():
        raise FileExistsError(f"Choose a new version path; archive already exists: {output}")
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        snapshot = Path(temp).resolve() / "site"
        files = {}
        with ExitStack() as stack:
            root_fd = None
            if os.name != "nt":
                root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
                stack.callback(os.close, root_fd)
            for name, info in public_files(root, private_paths).items():
                dest = snapshot / name
                copy_verified_file(root, root_fd, name, info, dest)
                files[name] = dest
        if standalone:
            markup, types = standalone_template(files)
        placements = verify_html(files, launch_mode, check_frame_fallbacks)
        expected, slots, delivery_urls = media_hashes(
            manifest, files, placements, require_placements, new_site, parent_manifest
        )
        if standalone:
            for name, checksum in expected.items():
                with files[name].open("rb") as stream:
                    if digest(stream) != checksum:
                        raise ValueError(f"SHA-256 mismatch: {name}")
            staged = Path(temp) / "website.html"
            write_standalone(staged, markup, types, files, delivery_urls)
            publish_archive(staged, output)
            return len(files), slots
        staged = Path(temp) / "website.zip"
        with ZipFile(staged, "w", compression=ZIP_DEFLATED, strict_timestamps=False) as archive:
            for name, source in files.items():
                archive.write(source, name)
        with ZipFile(staged) as archive:
            if archive.namelist() != list(files):
                raise ValueError("Unexpected ZIP contents")
            for name, source in files.items():
                with archive.open(name) as member, source.open("rb") as original:
                    actual = digest(member)
                    if actual != digest(original) or actual != expected.get(name, actual):
                        raise ValueError(f"SHA-256 mismatch: {name}")
        publish_archive(staged, output)
    return len(files), slots


def main():
    if sys.argv[1:2] == ["--audit-html"]:
        parser = argparse.ArgumentParser(description="Read-only review of a delivered HTML file")
        parser.add_argument("--audit-html", required=True, type=Path)
        parser.add_argument("--accepted-sha256", help="Digest from the private accepted record")
        args = parser.parse_args()
        try:
            report = audit_html(args.audit_html, args.accepted_sha256)
        except (OSError, ValueError) as error:
            print(error, file=sys.stderr)
            return 1
        print(json.dumps(report, ensure_ascii=False))
        return int(bool(report["findings"]))
    parser = argparse.ArgumentParser(
        description=__doc__, epilog="Use --audit-html FILE for read-only review."
    )
    parser.add_argument("web_root", type=Path)
    parser.add_argument("media_manifest", type=Path)
    parser.add_argument("output_html", type=Path)
    parser.add_argument(
        "--require-placements", action="store_true", help="Require a site media placement ledger"
    )
    parser.add_argument(
        "--new-site", action="store_true", help="Verify the initial section media plan and sources"
    )
    parser.add_argument(
        "--parent-ledger",
        type=Path,
        help="Use the verified parent ledger to scope new placement requirements on revisions",
    )
    parser.add_argument(
        "--check-frame-fallbacks",
        action="store_true",
        help="Also verify iframe src fallbacks for supported browsers without srcdoc",
    )
    args = parser.parse_args()
    try:
        if args.output_html.suffix.lower() != ".html":
            raise ValueError("Deliver one standalone .html file")
        count, slots = package(
            args.web_root,
            args.media_manifest,
            args.output_html,
            require_placements=args.require_placements,
            new_site=args.new_site,
            parent_manifest=args.parent_ledger,
            check_frame_fallbacks=args.check_frame_fallbacks,
        )
    except (OSError, ValueError, BadZipFile) as error:
        print(error, file=sys.stderr)
        return 1
    print(f"{count} verified files, {slots} media slots: {args.output_html}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
