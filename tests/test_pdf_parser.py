"""Tests for PDF parser service."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from app.services.pdf_parser import PDFParserService, ParsedPDF, ParsedPage


class TestPDFParserService:
    """Tests for PDFParserService."""

    def test_parse_pdf_file_not_found(self):
        """Test that FileNotFoundError is raised for missing files."""
        parser = PDFParserService()

        with pytest.raises(FileNotFoundError):
            parser.parse_pdf("/nonexistent/file.pdf")

    def test_parse_pdf_invalid_extension(self, tmp_path):
        """Test that ValueError is raised for non-PDF files."""
        # Create a non-PDF file
        test_file = tmp_path / "test.txt"
        test_file.write_text("Not a PDF")

        parser = PDFParserService()

        with pytest.raises(ValueError, match="not a PDF"):
            parser.parse_pdf(test_file)

    @patch("app.services.pdf_parser.fitz")
    def test_parse_pdf_success(self, mock_fitz, tmp_path):
        """Test successful PDF parsing."""
        # Create a dummy PDF file
        test_file = tmp_path / "test.pdf"
        test_file.write_bytes(b"%PDF-1.4 dummy content")

        # Mock fitz document
        mock_page = MagicMock()
        mock_page.get_text.return_value = "Room 1: The Entry Hall\nA dusty chamber..."
        mock_page.get_images.return_value = []

        mock_doc = MagicMock()
        mock_doc.__len__ = MagicMock(return_value=1)
        mock_doc.__getitem__ = MagicMock(return_value=mock_page)
        mock_doc.metadata = {"title": "Test Module", "author": "Test Author"}

        mock_fitz.open.return_value = mock_doc

        parser = PDFParserService()
        result = parser.parse_pdf(test_file)

        assert isinstance(result, ParsedPDF)
        assert result.total_pages == 1
        assert len(result.pages) == 1
        assert "Room 1" in result.full_text

    def test_parsed_pdf_full_text(self):
        """Test ParsedPDF full_text property."""
        pages = [
            ParsedPage(page_number=1, text="Page 1 content", has_images=False, image_count=0),
            ParsedPage(page_number=2, text="Page 2 content", has_images=True, image_count=2),
        ]

        parsed = ParsedPDF(
            file_path="/test.pdf",
            total_pages=2,
            pages=pages,
            metadata={},
        )

        assert "Page 1" in parsed.full_text
        assert "Page 2" in parsed.full_text
        assert parsed.text_by_page[1] == "Page 1 content"
        assert parsed.text_by_page[2] == "Page 2 content"
