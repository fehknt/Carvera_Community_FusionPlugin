
import re
from typing import Final, TextIO

class Line():

    _BODY_RE: Final = re.compile(r""
        r"(?P<N>N[0-9]+ *)?" # line number
        r"(?P<line>"         # line w/o number
        r"(M(?P<M>[0-9]+) *)?" # M-code
        r"(G(?P<G>[0-9]+(?:\.[0-9]*)?) *)?" # G-code
        r"(T(?P<T>[0-9]+))?" # Tool
        r".+)",              # to end of line
        re.IGNORECASE | re.DOTALL)

    _PARSE_LINE_RE: Final = re.compile(r""
            r"(G(?P<G>[0-9]+(\.[0-9]*)?)[^XYZFAR]*)?"
            r"(?P<XY>((X-?[0-9]+(\.[0-9]*)?)[^XYZFAR]*)?((Y-?[0-9]+(\.[0-9]*)?)[^XYZFAR]*)?)"
            r"(A(?P<A>-?[0-9]+(\.[0-9]*)?)[^XYZFAR]*)?"
            r"(R(?P<R>-?[0-9]+(\.[0-9]*)?)[^XYZFAR]*)?"
            r"(Z(?P<Z>-?[0-9]+(\.[0-9]*)?)[^XYZFAR]*)?"
            r"(F(?P<F>-?[0-9]+(\.[0-9]*)?)[^XYZFAR]*)?",
            re.IGNORECASE)
    
    _GCODES_RE: Final = re.compile(r"G([0-9]+(?:\.[0-9]*)?)")

    _TOOL_COMMENT_REG: Final = re.compile(r"\(T[0-9]+\s.*\)$")

    _COMMENT_REG: Final = re.compile(r"^(?:\s*)\((.*)\)(?:\s*)$")

    _RE_FEED = re.compile(r'(^|\s)F[+-]?\d+(?:\.\d*)?(?=\s|$)', re.IGNORECASE)

    # Work offset words: G54-G59 and G54.1 with its P word.
    _RE_WORK_OFFSET = re.compile(
        r"(?<![A-Z])G0*(?:54\.1\s*P\s*\d+|5[4-9])(?![0-9.])\s*",
        re.IGNORECASE,
    )

    @classmethod
    def strip_work_offset(cls, line: str) -> str | None:
        """Remove work offset words from the code part of a line.

        Returns None when nothing but a line number is left, so the
        caller drops the line. Comments are left untouched.
        """
        hasNewline = line.endswith("\n")
        text = line[:-1] if hasNewline else line
        commentStart = text.find("(")
        code = text if commentStart < 0 else text[:commentStart]
        comment = "" if commentStart < 0 else text[commentStart:]
        if not cls._RE_WORK_OFFSET.search(code):
            return line
        stripped = cls._RE_WORK_OFFSET.sub("", code).rstrip()
        if re.fullmatch(r"\s*(N[0-9]+)?\s*", stripped, re.IGNORECASE) and not comment:
            return None
        if stripped and comment:
            stripped += " "
        return stripped + comment + ("\n" if hasNewline else "")

    @classmethod
    def write_line(cls, fileHandler: TextIO, line: str) -> None:
        """Write one line, removing an input line number when present."""
        return cls.write(fileHandler, line + "\n")

    @classmethod
    def write(cls, fileHandler: TextIO, line: str) -> None:
        """Write text after removing an input line number when present."""
        # Check if the line is numbered
        match = cls._BODY_RE.match(line)
        if match and match.group("N") is not None: # line is numbered
            # Remove the line number            
            line = re.sub(r"^N[0-9]+", "", line, count=1)
        fileHandler.write(line)

    @classmethod
    def remove_feed_from_line(cls, line: str) -> str:
        return cls._RE_FEED.sub(r'\1', line).strip()
