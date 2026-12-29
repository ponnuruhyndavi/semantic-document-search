import fitz

def extract_pdf(pdf_path):

    document = fitz.open(pdf_path)

    extracted_pages = []

    for page_number in range(min(2, len(document))):

        page = document[page_number]

        text = page.get_text("text")

        extracted_pages.append({
            "page": page_number + 1,
            "text": text
        })

    return extracted_pages


if __name__ == "__main__":

    pages = extract_pdf(
        "documents/fictional_handbook.pdf"
    )

    for page in pages:

        filename = (
            f"outputs/extracted_page_"
            f"{page['page']}.txt"
        )

        with open(filename, "w", encoding="utf-8") as file:
            file.write(page["text"])

        print("Extracted page:", page["page"])