
def clean_notes():
    # Read the dirty file (User content + Appended Old content)
    with open("notes.text", "r") as f:
        lines = f.readlines()

    # Find where the old content starts
    # Old content starts with "Headline Variations" (without blue diamond)
    # New content has "🔹 Additional Headline Variations"
    
    lines_content = "".join(lines)
    split_str = "Headline Variations"
    split_index = lines_content.find(split_str)
    
    # But wait, "Headline Variations" appears in the NEW content as "🔹 Additional Headline Variations"
    # I need to find the SECOND occurrence or the one WITHOUT "🔹 Additional ".
    # A safer split might be looking for the specific old content start or just the first occurrence of "Headline Variations" that is NOT "🔹 Additional Headline Variations".
    
    # Actually, simpler: The old file starts with "Headline Variations\n\nGen Z...".
    # The new file has "🔹 Additional Headline Variations".
    # So searching for "\nHeadline Variations" might work if there was a newline before. But there wasn't.
    # Searching for "want.Headline Variations" is too specific.
    
    # Let's search for the old file's unique start sequence.
    # The old file starts with: `Headline Variations\n\nGen Z’s Roster Dating Trend`
    
    marker = "Headline Variations\n\nGen Z’s Roster Dating Trend"
    split_index = lines_content.find(marker)
    
    if split_index == -1:
        # Maybe the newline is missing?
        # Try finding the exact boundary.
        # The new file ends with "ultimately want.."
        # The old file starts with "Headline Variations"
        # So "want..Headline Variations"
        
        # Let's try to regex or find the last "Headline Variations"
        import re
        matches = [m.start() for m in re.finditer(r"Headline Variations", lines_content)]
        if not matches:
             print("No 'Headline Variations' found.")
             return
        
        # The first match is likely "🔹 Additional Headline Variations" (index ~0)
        # The second match should be the old file.
        if len(matches) > 1:
            split_index = matches[-1] # Take the last one
        else:
             # Only one? Check if it is the "🔹" one.
             if "🔹" in lines_content[matches[0]-20:matches[0]]:
                 print("Only found the new header. Old one missing?")
                 return
             split_index = matches[0]

    # Now we have split_index.
    new_content_str = lines_content[:split_index]
    old_content_str = lines_content[split_index:]
    
    # Split old content into lines
    old_lines = old_content_str.splitlines()

    
    # Extract Image Prompts from old content
    image_prompts = []
    capture = False
    for line in old_lines:
        if line.startswith("Image ") and "Prompt" in line:
            capture = True
            image_prompts.append(line)
        elif capture:
            if line.strip() == "":
                image_prompts.append(line)
            elif any(header in line for header in ["Headline Variations", "Summary", "Main Article", "FAQs", "Final Thoughts"]):
                capture = False
            else:
                image_prompts.append(line)

    # Combine
    final_lines = new_content_lines + ["\n\n"] + image_prompts
    
    with open("notes_final.text", "w") as f:
        f.writelines(final_lines)
    
    print("Created notes_final.text with combined content.")

if __name__ == "__main__":
    clean_notes()
