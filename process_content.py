
import re

def parse_article_content(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    content = {
        "headline": "",
        "meta_description": "",
        "summary": "",
        "body": "",
        "faqs": [],
        "keywords": "",
        "final_thoughts": "",
        "image_prompts": []
    }

    current_section = None
    buffer = []

    def commit_section():
        nonlocal buffer
        text = "\n".join([line.strip() for line in buffer if line.strip()])
        if not text:
            return

        if current_section == "Headline Variations":
            # Just take the first line as the headline
            content["headline"] = [line.strip() for line in buffer if line.strip()][0]
        elif current_section == "Meta Description":
            content["meta_description"] = text
        elif current_section == "Summary":
            content["summary"] = text
        elif current_section == "Main Article":
             # We will process body specifically later, but for now store raw lines
             content["raw_body"] = buffer
        elif current_section == "FAQs":
             content["raw_faqs"] = buffer
        elif current_section == "News Keywords":
            content["keywords"] = text
        elif current_section == "Final Thoughts":
            content["final_thoughts"] = text
        elif current_section == "Image Prompt":
             content["image_prompts"].append(text)

        
        buffer = []

    for line in lines:
        line = line.strip()
        if not line:
            continue

        line_lower = line.lower()
        # Detect Section Headers
        if "headline" in line_lower and "carousel" not in line_lower:
            commit_section()
            current_section = "Headline Variations"
        elif "carousel headline" in line_lower:
             commit_section()
             current_section = "Carousel Headline" 
        elif "meta description" in line_lower or "meta desc" in line_lower:
            commit_section()
            current_section = "Meta Description"
        elif line_lower.startswith("summary") and len(line) < 20: 
            # flexible match for Summary
            commit_section()
            current_section = "Summary"
        elif "main article" in line_lower or line.startswith("H1:") or line.startswith("Body:"):
            commit_section()
            current_section = "Main Article"
            if line.startswith("H1:") or "main article" not in line_lower:
                buffer.append(line) # Include the title/first line of body
        elif "faqs" in line_lower or "frequently asked questions" in line_lower:
            commit_section()
            current_section = "FAQs"
        elif "keyword" in line_lower:
            commit_section()
            current_section = "News Keywords"
        elif "source" in line_lower:
            commit_section()
            current_section = "Sources Used"
        elif "final thought" in line_lower or "conclusion" in line_lower:
            commit_section()
            current_section = "Final Thoughts"
        elif "image" in line_lower and "prompt" in line_lower:
            commit_section()
            current_section = "Image Prompt"
        else:
            buffer.append(line)
    
    commit_section()

    # Process Body to HTML
    body_html = ""
    if "raw_body" in content:
        for line in content["raw_body"]:
            line = line.strip()
            if not line: continue
            
            if line.startswith("H1:"):
                title = line[3:].strip()
                # body_html += f"<h1>{title}</h1>" # Usually name is H1, so maybe H2/H3 in body? 
                # CMS "name" field is the title. The body usually shouldn't repeat H1 if the CMS renders it. 
                # But let's check prompt. prompt has H1 in Main Article.
                # Let's put it as H2 or just bold text if it's the same as article title.
                # Actually, standard practice: Title field is H1. Body starts with intro.
                # I'll convert H1: to <h2> for body or just ignore if it's redundant. 
                # Let's keep it as H2 to be safe.
                body_html += f"<h2>{title}</h2>"
            elif len(line) < 80 and not line.endswith(".") and not line.endswith("?"):
                 # Likely a subheader
                 body_html += f"<h3>{line}</h3>"
            else:
                body_html += f"<p>{line}</p>"
    
    # Process FAQs
    if "raw_faqs" in content:
        body_html += "<h3>FAQs</h3>"
        qs = []
        ans = []
        # Simple heuristic: Question usually ends with ?
        # But here lines might be split.
        # Let's look at the input:
        # Q
        # 
        # A
        
        faq_buffer = [l for l in content["raw_faqs"] if l.strip()]
        for i in range(0, len(faq_buffer), 2):
            if i+1 < len(faq_buffer):
                q = faq_buffer[i]
                a = faq_buffer[i+1]
                body_html += f"<h4>{q}</h4><p>{a}</p>"
            else:
                 # Orphan line
                 body_html += f"<p>{faq_buffer[i]}</p>"

    # Process Final Thoughts
    if content["final_thoughts"]:
        body_html += f"<h3>Final Thoughts</h3><p>{content['final_thoughts']}</p>"

    content["body"] = body_html
    return content

if __name__ == "__main__":
    import json
    parsed = parse_article_content("article_input.txt")
    print(json.dumps(parsed, indent=2))
