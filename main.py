import fitz
import json
import re

# --- STEP 1: PASTE YOUR COLOR TUPLE HERE ---
# Run find_drawing_color.py and paste the (r, g, b) tuple for your grey headings.
# NOTE: You must include the ( ) and commas.
TARGET_FILL_COLOR = (0.8100000023841858, 0.800000011920929, 0.800000011920929) 
# --- (The color above is a common grey, yours might be slightly different) ---


def extract_projects_by_location(pdf_path, output_path="projects_raw.json"):
    TARGET_HEADINGS = ["PROJECTS"]
    ALL_SECTION_HEADINGS = [
        "INTERNSHIPS", "PROJECTS", "ACADEMIC DETAILS",
        "TECHNICAL PROFICIENCY", "SUBJECTS/ELECTIVES",
        "POSITION OF RESPONSIBILITY", "SCHOLARSHIPS",
        "VOLUNTEER EXPERIENCE", "EXTRA CURRICULAR ACTIVITIES"
    ]
    
    normalized_target_headings = {h.replace(" ", "").upper() for h in TARGET_HEADINGS}
    normalized_all_headings = {h.replace(" ", "").upper() for h in ALL_SECTION_HEADINGS}

    doc = fitz.open(pdf_path)
    extracted_data = {heading: [] for heading in TARGET_HEADINGS}
    
    current_section_key = None

    for page in doc:
        # --- 1. Find all grey heading boxes ---
        grey_heading_rects = []
        for path in page.get_drawings():
            # Check if it's a rectangle with the target fill color
            if path["items"][0][0] == "re" and path.get("fill") == TARGET_FILL_COLOR:
                # Store its bounding box
                grey_heading_rects.append(fitz.Rect(path["rect"]))

        if not grey_heading_rects:
            continue # Skip pages with no headings

        # --- 2. Get all text blocks, sorted by vertical position ---
        page_data = page.get_text("dict")
        sorted_blocks = sorted(page_data["blocks"], key=lambda b: b["bbox"][1])

        for block in sorted_blocks:
            if not block.get("lines"):
                continue  # Skip image blocks
            
            block_rect = fitz.Rect(block["bbox"])
            
            # Reconstruct the full text of the block
            full_block_text = " ".join([
                span["text"] for line in block["lines"] for span in line["spans"]
            ]).strip()

            if not full_block_text:
                continue

            normalized_block_text = full_block_text.replace(" ", "").upper()
            
            # --- 3. Check if this text block is a heading ---
            is_heading = False
            # Check if the text block is *inside* any of our grey heading boxes
            for grey_rect in grey_heading_rects:
                if grey_rect.contains(block_rect):
                    is_heading = True
                    break
            
            if is_heading:
                # This block is a heading. Use it to set our state.
                if normalized_block_text in normalized_target_headings:
                    # It's a heading we want to capture (e.g., "PROJECTS")
                    current_section_key = [h for h in TARGET_HEADINGS if h.replace(" ", "").upper() == normalized_block_text][0]
                elif normalized_block_text in normalized_all_headings:
                    # It's a different heading (e.g., "POSITION OF RESPONSIBILITY")
                    # Stop capturing.
                    current_section_key = None
            else:
                # This block is regular text.
                # If we are in a section we care about, append the text.
                if current_section_key:
                    extracted_data[current_section_key].append(full_block_text)
    
    final_data = {
        key: "\n".join(value) for key, value in extracted_data.items()
    }
    
    with open(output_path, "w") as f:
        json.dump(final_data, f, indent=4)
        
    print(f"Successfully extracted data to '{output_path}'")
    print("Extracted Sections:", [key for key, value in final_data.items() if value])

# Run the extraction
extract_projects_by_location("Primary_revised2.pdf")