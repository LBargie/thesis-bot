import click
from docling.document_converter import DocumentConverter
from loguru import logger


def parse_to_docling(path: str) -> None:
    """Parse a document from the given path and save it as a DoclingDocument JSON file."""
    converter = DocumentConverter()
    doc = converter.convert(path).document
    doc.save_as_json("thesis.json")


@click.command()
@click.option("--path", "-p", type=click.Path(exists=True))
def main(path: str) -> None:
    logger.info(f"Parsing document at {path} to Docling format...")
    parse_to_docling(path)
    logger.info("Parsing complete. Saved as thesis.json.")


if __name__ == "__main__":
    main()
