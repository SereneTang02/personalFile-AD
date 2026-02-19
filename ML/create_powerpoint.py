"""
Create Complete PowerPoint Presentation
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
import os

# Create presentation
prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(7.5)

# Define colors
COLOR_BLUE = RGBColor(52, 152, 219)
COLOR_GREEN = RGBColor(46, 204, 113)
COLOR_RED = RGBColor(231, 76, 60)
COLOR_DARK = RGBColor(44, 62, 80)

def add_title_slide(prs, title, subtitle):
    """Add title slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout

    # Background color
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(41, 128, 185)

    # Title
    title_box = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(8), Inches(1))
    title_frame = title_box.text_frame
    title_frame.text = title
    title_frame.paragraphs[0].font.size = Pt(44)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
    title_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Subtitle
    subtitle_box = slide.shapes.add_textbox(Inches(1), Inches(4), Inches(8), Inches(0.8))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.text = subtitle
    subtitle_frame.paragraphs[0].font.size = Pt(24)
    subtitle_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
    subtitle_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

def add_content_slide(prs, title, image_path, bullet_points=None):
    """Add content slide with image and optional bullets"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    title_frame.text = title
    title_frame.paragraphs[0].font.size = Pt(32)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = COLOR_BLUE

    # Add image if exists
    if image_path and os.path.exists(image_path):
        if bullet_points:
            # Image on right, bullets on left
            slide.shapes.add_picture(image_path, Inches(5.2), Inches(1.2),
                                    width=Inches(4.3), height=Inches(5.8))

            # Bullet points
            text_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.2),
                                               Inches(4.5), Inches(5.8))
            text_frame = text_box.text_frame
            text_frame.word_wrap = True

            for point in bullet_points:
                p = text_frame.add_paragraph()
                p.text = point
                p.level = 0
                p.font.size = Pt(16)
                p.space_before = Pt(6)
                p.space_after = Pt(6)
        else:
            # Full width image
            slide.shapes.add_picture(image_path, Inches(0.5), Inches(1.2),
                                    width=Inches(9), height=Inches(5.8))

    return slide

def add_key_numbers_slide(prs):
    """Add key numbers summary slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    title_frame.text = "Key Numbers to Remember"
    title_frame.paragraphs[0].font.size = Pt(32)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = COLOR_BLUE

    # Numbers in boxes
    numbers = [
        ("10,000", "Total Samples", COLOR_BLUE),
        ("48", "Feature Dimensions", COLOR_GREEN),
        ("96%", "Top 10 Hit Rate", COLOR_RED),
        ("0.80", "AUC Score", RGBColor(241, 196, 15)),
        ("248", "Decision Trees", RGBColor(155, 89, 182)),
        ("81%", "Recall Rate", RGBColor(26, 188, 156))
    ]

    x_start = 0.8
    y_start = 2
    box_width = 2.6
    box_height = 1.8
    spacing = 0.4

    for i, (number, label, color) in enumerate(numbers):
        row = i // 3
        col = i % 3
        x = x_start + col * (box_width + spacing)
        y = y_start + row * (box_height + spacing)

        # Box
        box = slide.shapes.add_shape(1, Inches(x), Inches(y),
                                     Inches(box_width), Inches(box_height))
        box.fill.solid()
        box.fill.fore_color.rgb = color
        box.line.color.rgb = color

        # Number
        text_frame = box.text_frame
        text_frame.clear()
        p = text_frame.paragraphs[0]
        p.text = number
        p.font.size = Pt(36)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255)
        p.alignment = PP_ALIGN.CENTER
        text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE

        # Label below
        label_box = slide.shapes.add_textbox(Inches(x), Inches(y + box_height + 0.05),
                                            Inches(box_width), Inches(0.4))
        label_frame = label_box.text_frame
        label_frame.text = label
        label_frame.paragraphs[0].font.size = Pt(14)
        label_frame.paragraphs[0].font.bold = True
        label_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# Create presentation
print("Creating PowerPoint presentation...")

# Slide 1: Title
add_title_slide(prs,
                "Food Rescue Hub\nRecommendation System",
                "Machine Learning Powered Food Waste Reduction")

# Slide 2: Dataset Overview
add_content_slide(prs,
                 "Dataset Overview",
                 "Presentation_Materials/01_dataset_overview.png",
                 [
                     "• 10,000 user-item interaction samples",
                     "• 1,995 unique users",
                     "• 332 product listings",
                     "• 504 partner stores",
                     "• 48 feature dimensions",
                     "• Labels: Viewed (73.7%), Clicked (15.6%), Purchased (10.7%)"
                 ])

# Slide 3: User Behavior Analysis
add_content_slide(prs,
                 "User Behavior Analysis",
                 "Presentation_Materials/02_user_behavior_analysis.png",
                 [
                     "• User activity segmentation from new to power users",
                     "• Peak usage during lunch and dinner",
                     "• Weekend shows higher engagement",
                     "• Distance strongly impacts conversion",
                     "• <2km has 3× higher conversion rate"
                 ])

# Slide 4: Feature Engineering
add_content_slide(prs,
                 "Feature Engineering - 48 Dimensions",
                 "Presentation_Materials/all_features_compact.png")

# Slide 5: Model Architecture
add_content_slide(prs,
                 "System Architecture",
                 "Presentation_Materials/Architecture_Diagram_HighRes.png")

# Slide 6: Training & Optimization
add_content_slide(prs,
                 "Training & Optimization",
                 "Presentation_Materials/model_comparison_simple.png",
                 [
                     "• Stage 1: Base model with 10K balanced samples",
                     "• Stage 2: Optuna optimization (50 trials)",
                     "• 10.3% recall improvement",
                     "• Final: 248 trees, depth=3, lr=0.026",
                     "• Training time: 0.12 seconds"
                 ])

# Slide 7: Model Performance
add_content_slide(prs,
                 "Model Performance",
                 "Presentation_Materials/09_roc_curve.png",
                 [
                     "• AUC-ROC: 0.80 (excellent discrimination)",
                     "• Recall: 81% (finds interested users)",
                     "• Precision: 77% (relevant recommendations)",
                     "• Top 10 Hit Rate: 96%",
                     "• 9.6 out of 10 recommendations clicked!"
                 ])

# Slide 8: Feature Importance
add_content_slide(prs,
                 "Feature Importance Insights",
                 "Presentation_Materials/07_feature_importance.png",
                 [
                     "🥇 Distance (388): Most critical factor",
                     "🥈 Rescue Price (301): Price sensitivity",
                     "🥉 Pickup Time (292): Urgency matters",
                     "",
                     "Product Strategy:",
                     "  → Prioritize nearby stores (<2km)",
                     "  → Highlight low-priced items (<$5)",
                     "  → Dynamic ranking by urgency"
                 ])

# Slide 9: Key Numbers
add_key_numbers_slide(prs)

# Slide 10: Conclusion
slide = prs.slides.add_slide(prs.slide_layouts[6])
background = slide.background
fill = background.fill
fill.solid()
fill.fore_color.rgb = RGBColor(46, 204, 113)

title_box = slide.shapes.add_textbox(Inches(1), Inches(1.5), Inches(8), Inches(1))
title_frame = title_box.text_frame
title_frame.text = "Summary"
title_frame.paragraphs[0].font.size = Pt(40)
title_frame.paragraphs[0].font.bold = True
title_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
title_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

content_box = slide.shapes.add_textbox(Inches(1.5), Inches(3), Inches(7), Inches(3.5))
content_frame = content_box.text_frame
content_frame.word_wrap = True

points = [
    "✓ Built on 10,000 samples with 48 features",
    "✓ LightGBM with 248 optimized trees",
    "✓ Achieved 96% Top 10 hit rate",
    "✓ Identified distance, price, time as key drivers",
    "✓ Helps users find food & reduce waste"
]

for point in points:
    p = content_frame.add_paragraph()
    p.text = point
    p.font.size = Pt(22)
    p.font.color.rgb = RGBColor(255, 255, 255)
    p.space_before = Pt(12)
    p.space_after = Pt(12)

# Slide 11: Thank You
slide = prs.slides.add_slide(prs.slide_layouts[6])
background = slide.background
fill = background.fill
fill.solid()
fill.fore_color.rgb = RGBColor(52, 152, 219)

thank_you_box = slide.shapes.add_textbox(Inches(2), Inches(3), Inches(6), Inches(1.5))
thank_you_frame = thank_you_box.text_frame
thank_you_frame.text = "Thank You!\n\nQuestions?"
thank_you_frame.paragraphs[0].font.size = Pt(48)
thank_you_frame.paragraphs[0].font.bold = True
thank_you_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
thank_you_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# Save presentation
output_path = "Presentation_Materials/Food_Rescue_Hub_Presentation.pptx"
prs.save(output_path)
print(f"\n[SUCCESS] PowerPoint created: {output_path}")
print(f"Total slides: {len(prs.slides)}")
print("\nSlide breakdown:")
print("  1. Title Slide")
print("  2. Dataset Overview")
print("  3. User Behavior Analysis")
print("  4. Feature Engineering (48 Dimensions)")
print("  5. System Architecture")
print("  6. Training & Optimization")
print("  7. Model Performance")
print("  8. Feature Importance")
print("  9. Key Numbers Summary")
print(" 10. Conclusion")
print(" 11. Thank You")
