import fitz  # PyMuPDF

doc = fitz.open("Primary_revised2.pdf")
page = doc[0]

# Get all drawings (lines, rectangles, etc.)
drawings = page.get_drawings()

print("Found rectangle fill colors:")
for path in drawings:
    # Check if it's a rectangle
    # 're' = rectangle
    if path["items"][0][0] == "re":
        fill_color = path.get("fill") # Get the fill color
        if fill_color:
            # Colors are (r, g, b) tuples, from 0.0 to 1.0
            print(f"- {fill_color}")

doc.close()
