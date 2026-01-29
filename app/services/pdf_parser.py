"""PDF parsing service using PyMuPDF."""

import logging
from dataclasses import dataclass
from pathlib import Path

import fitz  # PyMuPDF

logger = logging.getLogger(__name__)


@dataclass
class ParsedPage:
    """Represents a parsed PDF page."""

    page_number: int
    text: str
    has_images: bool
    image_count: int


@dataclass
class ParsedPDF:
    """Represents a fully parsed PDF document."""

    file_path: str
    total_pages: int
    pages: list[ParsedPage]
    metadata: dict

    @property
    def full_text(self) -> str:
        """Get concatenated text from all pages."""
        return "\n\n".join(
            f"--- Page {p.page_number} ---\n{p.text}" for p in self.pages
        )

    @property
    def text_by_page(self) -> dict[int, str]:
        """Get text indexed by page number."""
        return {p.page_number: p.text for p in self.pages}


class PDFParserService:
    """Service for parsing PDF files and extracting text."""

    def __init__(self) -> None:
        """Initialize the PDF parser service."""
        pass

    def parse_pdf(self, file_path: Path | str) -> ParsedPDF:
        """
        Parse a PDF file and extract text from all pages.

        Args:
            file_path: Path to the PDF file

        Returns:
            ParsedPDF object containing all extracted content

        Raises:
            FileNotFoundError: If the PDF file doesn't exist
            ValueError: If the file is not a valid PDF
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"PDF file not found: {file_path}")

        if file_path.suffix.lower() != ".pdf":
            raise ValueError(f"File is not a PDF: {file_path}")

        logger.info(f"Parsing PDF: {file_path}")

        try:
            doc = fitz.open(file_path)
        except Exception as e:
            raise ValueError(f"Failed to open PDF: {e}")

        pages: list[ParsedPage] = []

        for page_num in range(len(doc)):
            page = doc[page_num]

            # Extract text
            text = page.get_text("text")

            # Count images
            image_list = page.get_images()

            parsed_page = ParsedPage(
                page_number=page_num + 1,  # 1-indexed
                text=text.strip(),
                has_images=len(image_list) > 0,
                image_count=len(image_list),
            )
            pages.append(parsed_page)

        metadata = {
            "title": doc.metadata.get("title", ""),
            "author": doc.metadata.get("author", ""),
            "subject": doc.metadata.get("subject", ""),
            "creator": doc.metadata.get("creator", ""),
            "producer": doc.metadata.get("producer", ""),
        }

        doc.close()

        logger.info(f"Parsed {len(pages)} pages from {file_path}")

        return ParsedPDF(
            file_path=str(file_path),
            total_pages=len(pages),
            pages=pages,
            metadata=metadata,
        )

    def extract_text_blocks(self, file_path: Path | str) -> list[dict]:
        """
        Extract text blocks with position information.

        Useful for understanding document structure (headers, body text, etc.)

        Args:
            file_path: Path to the PDF file

        Returns:
            List of text blocks with position data
        """
        file_path = Path(file_path)
        doc = fitz.open(file_path)

        all_blocks: list[dict] = []

        for page_num in range(len(doc)):
            page = doc[page_num]
            blocks = page.get_text("dict")["blocks"]

            for block in blocks:
                if block.get("type") == 0:  # Text block
                    block_data = {
                        "page": page_num + 1,
                        "bbox": block.get("bbox"),
                        "lines": [],
                    }

                    for line in block.get("lines", []):
                        line_text = ""
                        for span in line.get("spans", []):
                            line_text += span.get("text", "")
                        if line_text.strip():
                            block_data["lines"].append(line_text.strip())

                    if block_data["lines"]:
                        all_blocks.append(block_data)

        doc.close()
        return all_blocks
