import fitz
import json
import re

def extract_projects_by_location(pdf_path, output_path="projects_raw.json"):
    TARGET_HEADINGS = ["INTERNSHIPS", "PROJECTS"]
    
    doc = fitz.open(pdf_path)
    extracted_data = {heading: [] for heading in TARGET_HEADINGS}
    
    current_section_key = None

    for page in doc:
        blocks = page.get_text("blocks")
        for block in blocks:
            block_text = block[4].strip()
            if not block_text:
                continue
            normalized_block_text = block_text.replace(" ", "").upper()
            is_heading = False
            for heading in TARGET_HEADINGS:
                if heading.replace(" ", "") == normalized_block_text:
                    current_section_key = heading
                    is_heading = True
                    break
            if not is_heading and current_section_key:
                extracted_data[current_section_key].append(block_text)
    final_data = {
        key: "\n".join(value) for key, value in extracted_data.items()
    }
    with open(output_path, "w") as f:
        json.dump(final_data, f, indent=4)
    print(f"Successfully extracted data to '{output_path}'")
    print("Extracted Sections:", [key for key, value in final_data.items() if value])

extract_projects_by_location("Primary_revised2.pdf")