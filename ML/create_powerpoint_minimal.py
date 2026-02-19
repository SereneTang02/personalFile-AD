"""
Create Modern Minimalist PowerPoint Presentation (16:9)
Clean design with beautiful color scheme
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
import os

# Create presentation with 16:9 aspect ratio
prs = Presentation()
prs.slide_width = Inches(13.333)  # 16:9 ratio
prs.slide_height = Inches(7.5)

# Modern Minimalist Color Palette
COLOR_PRIMARY = RGBColor(44, 62, 80)      # Deep navy - main text
COLOR_ACCENT = RGBColor(52, 152, 219)     # Modern blue - accent
COLOR_HIGHLIGHT = RGBColor(255, 107, 107) # Coral red - highlights
COLOR_SUCCESS = RGBColor(32, 201, 151)    # Mint green - success
COLOR_BG_LIGHT = RGBColor(248, 249, 250)  # Very light gray - backgrounds
COLOR_TEXT_LIGHT = RGBColor(127, 140, 141) # Light gray - secondary text

def add_minimal_title_slide(prs, title, subtitle):
    """Add minimalist title slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # White background
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(255, 255, 255)

    # Thin accent line at top
    line = slide.shapes.add_shape(1, Inches(0), Inches(0.1),
                                  Inches(13.333), Inches(0.08))
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_ACCENT
    line.line.fill.background()

    # Title (centered, large)
    title_box = slide.shapes.add_textbox(Inches(2), Inches(2.5),
                                        Inches(9.333), Inches(1.2))
    title_frame = title_box.text_frame
    title_frame.text = title
    title_frame.paragraphs[0].font.size = Pt(54)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = COLOR_PRIMARY
    title_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Subtitle (lighter, smaller)
    subtitle_box = slide.shapes.add_textbox(Inches(2), Inches(4),
                                           Inches(9.333), Inches(0.6))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.text = subtitle
    subtitle_frame.paragraphs[0].font.size = Pt(20)
    subtitle_frame.paragraphs[0].font.color.rgb = COLOR_TEXT_LIGHT
    subtitle_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Small accent dot
    dot = slide.shapes.add_shape(1, Inches(6.5), Inches(5),
                                Inches(0.333), Inches(0.333))
    dot.fill.solid()
    dot.fill.fore_color.rgb = COLOR_HIGHLIGHT
    dot.line.fill.background()

def add_minimal_content_slide(prs, title, image_path, bullets=None, accent_color=COLOR_ACCENT):
    """Add minimalist content slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # White background
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(255, 255, 255)

    # Title with accent underline
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5),
                                        Inches(11.733), Inches(0.7))
    title_frame = title_box.text_frame
    title_frame.text = title
    title_frame.paragraphs[0].font.size = Pt(36)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = COLOR_PRIMARY

    # Accent line under title
    line = slide.shapes.add_shape(1, Inches(0.8), Inches(1.15),
                                  Inches(2), Inches(0.05))
    line.fill.solid()
    line.fill.fore_color.rgb = accent_color
    line.line.fill.background()

    # Add image if exists
    if image_path and os.path.exists(image_path):
        if bullets:
            # Image on right (larger)
            slide.shapes.add_picture(image_path, Inches(7.5), Inches(1.8),
                                    width=Inches(5.3), height=Inches(5.2))

            # Bullets on left with minimal style
            for i, point in enumerate(bullets):
                y_pos = 2 + i * 0.55

                # Bullet dot
                dot = slide.shapes.add_shape(1, Inches(1), Inches(y_pos + 0.12),
                                           Inches(0.12), Inches(0.12))
                dot.fill.solid()
                dot.fill.fore_color.rgb = accent_color
                dot.line.fill.background()

                # Bullet text
                text_box = slide.shapes.add_textbox(Inches(1.3), Inches(y_pos),
                                                   Inches(5.8), Inches(0.5))
                text_frame = text_box.text_frame
                text_frame.text = point.replace("• ", "")
                text_frame.paragraphs[0].font.size = Pt(15)
                text_frame.paragraphs[0].font.color.rgb = COLOR_PRIMARY
        else:
            # Full width image with padding
            slide.shapes.add_picture(image_path, Inches(0.8), Inches(1.8),
                                    width=Inches(11.733), height=Inches(5.2))

    return slide

def add_minimal_metrics_slide(prs):
    """Add minimal metrics slide with cards"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # White background
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(255, 255, 255)

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5),
                                        Inches(11.733), Inches(0.7))
    title_frame = title_box.text_frame
    title_frame.text = "Key Metrics"
    title_frame.paragraphs[0].font.size = Pt(36)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = COLOR_PRIMARY

    # Accent line
    line = slide.shapes.add_shape(1, Inches(0.8), Inches(1.15),
                                  Inches(2), Inches(0.05))
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_ACCENT
    line.line.fill.background()

    # Metrics with minimal card design
    metrics = [
        ("10,000", "Samples", COLOR_ACCENT),
        ("48", "Features", COLOR_SUCCESS),
        ("96%", "Hit Rate", COLOR_HIGHLIGHT),
        ("0.80", "AUC", RGBColor(155, 89, 182)),
        ("248", "Trees", RGBColor(241, 196, 15)),
        ("81%", "Recall", RGBColor(52, 152, 219))
    ]

    x_start = 1.5
    y_start = 2.5
    card_width = 3.2
    card_height = 2.2
    spacing_x = 0.5
    spacing_y = 0.5

    for i, (number, label, color) in enumerate(metrics):
        row = i // 3
        col = i % 3
        x = x_start + col * (card_width + spacing_x)
        y = y_start + row * (card_height + spacing_y)

        # Card background (very subtle)
        card = slide.shapes.add_shape(1, Inches(x), Inches(y),
                                     Inches(card_width), Inches(card_height))
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_BG_LIGHT
        card.line.fill.background()

        # Colored accent bar at top
        accent_bar = slide.shapes.add_shape(1, Inches(x), Inches(y),
                                           Inches(card_width), Inches(0.1))
        accent_bar.fill.solid()
        accent_bar.fill.fore_color.rgb = color
        accent_bar.line.fill.background()

        # Number
        num_box = slide.shapes.add_textbox(Inches(x), Inches(y + 0.5),
                                          Inches(card_width), Inches(0.8))
        num_frame = num_box.text_frame
        num_frame.text = number
        num_frame.paragraphs[0].font.size = Pt(42)
        num_frame.paragraphs[0].font.bold = True
        num_frame.paragraphs[0].font.color.rgb = color
        num_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

        # Label
        label_box = slide.shapes.add_textbox(Inches(x), Inches(y + 1.4),
                                            Inches(card_width), Inches(0.5))
        label_frame = label_box.text_frame
        label_frame.text = label
        label_frame.paragraphs[0].font.size = Pt(16)
        label_frame.paragraphs[0].font.color.rgb = COLOR_TEXT_LIGHT
        label_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

def add_minimal_closing_slide(prs, title, points, bg_color):
    """Add minimal closing slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Colored background
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = bg_color

    # Title
    title_box = slide.shapes.add_textbox(Inches(2), Inches(1.5),
                                        Inches(9.333), Inches(1))
    title_frame = title_box.text_frame
    title_frame.text = title
    title_frame.paragraphs[0].font.size = Pt(44)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
    title_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Points
    if points:
        for i, point in enumerate(points):
            y_pos = 3 + i * 0.6

            # Check mark
            check_box = slide.shapes.add_textbox(Inches(2.5), Inches(y_pos),
                                                Inches(0.4), Inches(0.4))
            check_frame = check_box.text_frame
            check_frame.text = "✓"
            check_frame.paragraphs[0].font.size = Pt(20)
            check_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)

            # Point text
            text_box = slide.shapes.add_textbox(Inches(3.2), Inches(y_pos),
                                               Inches(7.5), Inches(0.5))
            text_frame = text_box.text_frame
            text_frame.text = point
            text_frame.paragraphs[0].font.size = Pt(19)
            text_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)

# Create presentation
print("Creating minimalist PowerPoint presentation (16:9)...")

# Slide 1: Title
add_minimal_title_slide(prs,
                       "Food Rescue Hub\nRecommendation System",
                       "ML-Powered Food Waste Reduction Platform")

# Slide 2: Dataset Overview
add_minimal_content_slide(prs,
                         "Dataset Overview",
                         "Presentation_Materials/01_dataset_overview.png",
                         [
                             "10,000 user-item interactions",
                             "1,995 users, 332 items, 504 stores",
                             "48 feature dimensions",
                             "Labels: 73.7% viewed, 15.6% clicked, 10.7% purchased"
                         ],
                         COLOR_ACCENT)

# Slide 3: User Behavior
add_minimal_content_slide(prs,
                         "User Behavior Insights",
                         "Presentation_Materials/02_user_behavior_analysis.png",
                         [
                             "Peak usage: lunch and dinner periods",
                             "Weekend shows higher engagement",
                             "Distance critically impacts conversion",
                             "<2km radius: 3× higher conversion rate"
                         ],
                         COLOR_SUCCESS)

# Slide 4: Feature Engineering
add_minimal_content_slide(prs,
                         "Feature Engineering - 48 Dimensions",
                         "Presentation_Materials/all_features_compact.png",
                         None,
                         COLOR_HIGHLIGHT)

# Slide 5: Architecture
add_minimal_content_slide(prs,
                         "System Architecture",
                         "Presentation_Materials/Architecture_Diagram_HighRes.png",
                         None,
                         COLOR_ACCENT)

# Slide 6: Training
add_minimal_content_slide(prs,
                         "Training & Optimization",
                         "Presentation_Materials/model_comparison_simple.png",
                         [
                             "Base model: 10K balanced samples",
                             "Optuna optimization: 50 trials",
                             "10.3% recall improvement",
                             "Final: 248 trees, depth 3, lr 0.026"
                         ],
                         COLOR_SUCCESS)

# Slide 7: Performance
add_minimal_content_slide(prs,
                         "Model Performance",
                         "Presentation_Materials/09_roc_curve.png",
                         [
                             "AUC: 0.80 (excellent)",
                             "Recall: 81%",
                             "Precision: 77%",
                             "Top 10 Hit Rate: 96%"
                         ],
                         COLOR_HIGHLIGHT)

# Slide 8: Feature Importance
add_minimal_content_slide(prs,
                         "Feature Importance",
                         "Presentation_Materials/07_feature_importance.png",
                         [
                             "Distance (388): Critical factor",
                             "Price (301): High sensitivity",
                             "Pickup Time (292): Urgency matters",
                             "",
                             "Strategy: Prioritize nearby + low-priced items"
                         ],
                         COLOR_ACCENT)

# Slide 9: Key Metrics
add_minimal_metrics_slide(prs)

# Slide 10: Summary
add_minimal_closing_slide(prs,
                         "Summary",
                         [
                             "Built on 10K samples with 48 features",
                             "LightGBM with 248 optimized trees",
                             "96% recommendation hit rate",
                             "Distance, price, time drive decisions",
                             "Reduces food waste effectively"
                         ],
                         COLOR_ACCENT)

# Slide 11: Thank You
slide = prs.slides.add_slide(prs.slide_layouts[6])
background = slide.background
fill = background.fill
fill.solid()
fill.fore_color.rgb = RGBColor(255, 255, 255)

# Simple thank you with accent
thank_box = slide.shapes.add_textbox(Inches(4), Inches(3),
                                    Inches(5.333), Inches(1.5))
thank_frame = thank_box.text_frame
thank_frame.text = "Thank You"
thank_frame.paragraphs[0].font.size = Pt(52)
thank_frame.paragraphs[0].font.bold = True
thank_frame.paragraphs[0].font.color.rgb = COLOR_PRIMARY
thank_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

question_box = slide.shapes.add_textbox(Inches(4), Inches(4.5),
                                       Inches(5.333), Inches(0.8))
question_frame = question_box.text_frame
question_frame.text = "Questions?"
question_frame.paragraphs[0].font.size = Pt(28)
question_frame.paragraphs[0].font.color.rgb = COLOR_TEXT_LIGHT
question_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# Small accent element
dot = slide.shapes.add_shape(1, Inches(6.5), Inches(5.5),
                            Inches(0.333), Inches(0.333))
dot.fill.solid()
dot.fill.fore_color.rgb = COLOR_ACCENT
dot.line.fill.background()

# Save
output_path = "Presentation_Materials/Food_Rescue_Hub_Presentation_16x9.pptx"
prs.save(output_path)

print(f"\n[SUCCESS] Minimalist PowerPoint created!")
print(f"File: {output_path}")
print(f"Format: 16:9 (Widescreen)")
print(f"Total slides: {len(prs.slides)}")
print(f"Style: Modern Minimalist")
print("\nColor Scheme:")
print("  - Primary: Deep Navy (#2C3E50)")
print("  - Accent: Modern Blue (#3498DB)")
print("  - Highlight: Coral Red (#FF6B6B)")
print("  - Success: Mint Green (#20C997)")
print("  - Background: Pure White with subtle grays")
