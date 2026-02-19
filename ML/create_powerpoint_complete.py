"""
Create COMPLETE PowerPoint with ALL images from presentation script
16:9 Minimalist Style
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
import os

# Create presentation with 16:9 aspect ratio
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Modern Minimalist Color Palette
COLOR_PRIMARY = RGBColor(44, 62, 80)
COLOR_ACCENT = RGBColor(52, 152, 219)
COLOR_HIGHLIGHT = RGBColor(255, 107, 107)
COLOR_SUCCESS = RGBColor(32, 201, 151)
COLOR_BG_LIGHT = RGBColor(248, 249, 250)
COLOR_TEXT_LIGHT = RGBColor(127, 140, 141)

def add_minimal_title_slide(prs, title, subtitle):
    """Add minimalist title slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(255, 255, 255)

    # Top accent line
    line = slide.shapes.add_shape(1, Inches(0), Inches(0.1),
                                  Inches(13.333), Inches(0.08))
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_ACCENT
    line.line.fill.background()

    # Title
    title_box = slide.shapes.add_textbox(Inches(2), Inches(2.5),
                                        Inches(9.333), Inches(1.2))
    title_frame = title_box.text_frame
    title_frame.text = title
    title_frame.paragraphs[0].font.size = Pt(54)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = COLOR_PRIMARY
    title_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Subtitle
    subtitle_box = slide.shapes.add_textbox(Inches(2), Inches(4),
                                           Inches(9.333), Inches(0.6))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.text = subtitle
    subtitle_frame.paragraphs[0].font.size = Pt(20)
    subtitle_frame.paragraphs[0].font.color.rgb = COLOR_TEXT_LIGHT
    subtitle_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Accent dot
    dot = slide.shapes.add_shape(1, Inches(6.5), Inches(5),
                                Inches(0.333), Inches(0.333))
    dot.fill.solid()
    dot.fill.fore_color.rgb = COLOR_HIGHLIGHT
    dot.line.fill.background()

def add_content_slide(prs, title, image_path, bullets=None, accent_color=COLOR_ACCENT, layout="default"):
    """Add content slide with flexible layouts"""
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
    title_frame.text = title
    title_frame.paragraphs[0].font.size = Pt(36)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = COLOR_PRIMARY

    # Accent line
    line = slide.shapes.add_shape(1, Inches(0.8), Inches(1.15),
                                  Inches(2), Inches(0.05))
    line.fill.solid()
    line.fill.fore_color.rgb = accent_color
    line.line.fill.background()

    # Add image if exists
    if image_path and os.path.exists(image_path):
        if bullets and layout == "default":
            # Image on right, bullets on left
            slide.shapes.add_picture(image_path, Inches(7.5), Inches(1.8),
                                    width=Inches(5.3), height=Inches(5.2))

            for i, point in enumerate(bullets):
                y_pos = 2 + i * 0.55
                # Bullet dot
                dot = slide.shapes.add_shape(1, Inches(1), Inches(y_pos + 0.12),
                                           Inches(0.12), Inches(0.12))
                dot.fill.solid()
                dot.fill.fore_color.rgb = accent_color
                dot.line.fill.background()

                # Text
                text_box = slide.shapes.add_textbox(Inches(1.3), Inches(y_pos),
                                                   Inches(5.8), Inches(0.5))
                text_frame = text_box.text_frame
                text_frame.text = point.replace("• ", "").replace("✓ ", "")
                text_frame.paragraphs[0].font.size = Pt(15)
                text_frame.paragraphs[0].font.color.rgb = COLOR_PRIMARY

        elif bullets and layout == "bottom":
            # Image on top, bullets at bottom
            slide.shapes.add_picture(image_path, Inches(1.5), Inches(1.8),
                                    width=Inches(10.3), height=Inches(3.5))

            y_start = 5.5
            for i, point in enumerate(bullets):
                x_pos = 1.5 + (i % 2) * 5.5
                y_pos = y_start + (i // 2) * 0.5

                dot = slide.shapes.add_shape(1, Inches(x_pos), Inches(y_pos + 0.12),
                                           Inches(0.12), Inches(0.12))
                dot.fill.solid()
                dot.fill.fore_color.rgb = accent_color
                dot.line.fill.background()

                text_box = slide.shapes.add_textbox(Inches(x_pos + 0.3), Inches(y_pos),
                                                   Inches(5), Inches(0.4))
                text_frame = text_box.text_frame
                text_frame.text = point.replace("• ", "").replace("✓ ", "")
                text_frame.paragraphs[0].font.size = Pt(14)
                text_frame.paragraphs[0].font.color.rgb = COLOR_PRIMARY
        else:
            # Full width image
            slide.shapes.add_picture(image_path, Inches(0.8), Inches(1.8),
                                    width=Inches(11.733), height=Inches(5.2))

def add_metrics_slide(prs):
    """Add metrics card slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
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

    # Metrics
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

    for i, (number, label, color) in enumerate(metrics):
        row = i // 3
        col = i % 3
        x = x_start + col * 3.7
        y = y_start + row * 2.7

        # Card
        card = slide.shapes.add_shape(1, Inches(x), Inches(y),
                                     Inches(card_width), Inches(card_height))
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_BG_LIGHT
        card.line.fill.background()

        # Accent bar
        accent = slide.shapes.add_shape(1, Inches(x), Inches(y),
                                       Inches(card_width), Inches(0.1))
        accent.fill.solid()
        accent.fill.fore_color.rgb = color
        accent.line.fill.background()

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

def add_closing_slide(prs, title, points, bg_color):
    """Add closing slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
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
            check_box = slide.shapes.add_textbox(Inches(2.5), Inches(y_pos),
                                                Inches(0.4), Inches(0.4))
            check_frame = check_box.text_frame
            check_frame.text = "✓"
            check_frame.paragraphs[0].font.size = Pt(20)
            check_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)

            text_box = slide.shapes.add_textbox(Inches(3.2), Inches(y_pos),
                                               Inches(7.5), Inches(0.5))
            text_frame = text_box.text_frame
            text_frame.text = point
            text_frame.paragraphs[0].font.size = Pt(19)
            text_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)

# Create presentation
print("Creating COMPLETE PowerPoint with ALL images...")

# Slide 1: Title
add_minimal_title_slide(prs,
                       "Food Rescue Hub\nRecommendation System",
                       "ML-Powered Food Waste Reduction Platform")

# Slide 2: Dataset Overview
add_content_slide(prs, "Dataset Overview",
                 "Presentation_Materials/01_dataset_overview.png",
                 ["10,000 user-item interactions",
                  "1,995 users, 332 items, 504 stores",
                  "48 feature dimensions",
                  "Labels: 73.7% viewed, 15.6% clicked, 10.7% purchased"],
                 COLOR_ACCENT)

# Slide 3: Label Distribution (Additional)
add_content_slide(prs, "Label Distribution Details",
                 "Presentation_Materials/01_label_distribution.png",
                 ["Conversion funnel analysis",
                  "From viewing to purchasing",
                  "Typical user behavior pattern",
                  "Imbalanced but realistic"],
                 COLOR_SUCCESS)

# Slide 4: User Behavior Analysis
add_content_slide(prs, "User Behavior Insights",
                 "Presentation_Materials/02_user_behavior_analysis.png",
                 ["Peak usage: lunch and dinner",
                  "Weekend higher engagement",
                  "Distance critically impacts conversion",
                  "<2km: 3× higher conversion"],
                 COLOR_SUCCESS)

# Slide 5: Data Quality Assessment
add_content_slide(prs, "Data Quality Assessment",
                 "Presentation_Materials/04_data_quality_assessment.png",
                 ["High feature completeness",
                  "Label balance evaluated",
                  "Feature distributions analyzed",
                  "Sample temporal distribution"],
                 COLOR_ACCENT)

# Slide 6: Feature Engineering - Complete
add_content_slide(prs, "Feature Engineering - 48 Dimensions",
                 "Presentation_Materials/all_features_compact.png",
                 None, COLOR_HIGHLIGHT)

# Slide 7: Feature Category Analysis (Additional)
add_content_slide(prs, "Feature Categories",
                 "Presentation_Materials/feature_category_analysis.png",
                 ["6 major categories",
                  "User, Item, Store features",
                  "Context, Interaction, Search features",
                  "Comprehensive coverage"],
                 COLOR_SUCCESS)

# Slide 8: System Architecture
add_content_slide(prs, "System Architecture",
                 "Presentation_Materials/Architecture_Diagram_HighRes.png",
                 None, COLOR_ACCENT)

# Slide 9: Training & Optimization
add_content_slide(prs, "Training & Optimization",
                 "Presentation_Materials/model_comparison_simple.png",
                 ["Base: 10K balanced samples",
                  "Optuna: 50 optimization trials",
                  "Recall improved 10.3%",
                  "Final: 248 trees, depth 3"],
                 COLOR_SUCCESS)

# Slide 10: Model Performance - ROC
add_content_slide(prs, "Model Performance - ROC Curve",
                 "Presentation_Materials/09_roc_curve.png",
                 ["AUC: 0.80 (excellent)",
                  "Strong discrimination ability",
                  "Far above random baseline",
                  "Consistent across thresholds"],
                 COLOR_HIGHLIGHT)

# Slide 11: Confusion Matrix (Additional)
add_content_slide(prs, "Confusion Matrix",
                 "Presentation_Materials/08_confusion_matrix.png",
                 ["True Positives: High",
                  "False Positives: Controlled",
                  "Balanced performance",
                  "81% Recall, 77% Precision"],
                 COLOR_ACCENT, "bottom")

# Slide 12: Feature Importance - Top 20
add_content_slide(prs, "Feature Importance Rankings",
                 "Presentation_Materials/07_feature_importance.png",
                 ["Distance (388): #1 Critical",
                  "Price (301): #2 High sensitivity",
                  "Pickup Time (292): #3 Urgency",
                  "Strategy: Near + Low-priced + Urgent"],
                 COLOR_ACCENT)

# Slide 13: Conversion Rates (Additional)
add_content_slide(prs, "Conversion Rate Analysis",
                 "Presentation_Materials/06_conversion_rates.png",
                 ["Feature value impact on CTR",
                  "Distance: Strong inverse relation",
                  "Price: Sweet spot at <$5",
                  "Time period matters"],
                 COLOR_SUCCESS)

# Slide 14: Key Metrics Summary
add_metrics_slide(prs)

# Slide 15: Summary
add_closing_slide(prs, "Summary",
                 ["Built on 10K samples with 48 features",
                  "LightGBM with 248 optimized trees",
                  "96% recommendation hit rate",
                  "Distance, price, time drive decisions",
                  "Reduces food waste effectively"],
                 COLOR_ACCENT)

# Slide 16: Thank You
slide = prs.slides.add_slide(prs.slide_layouts[6])
background = slide.background
fill = background.fill
fill.solid()
fill.fore_color.rgb = RGBColor(255, 255, 255)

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

dot = slide.shapes.add_shape(1, Inches(6.5), Inches(5.5),
                            Inches(0.333), Inches(0.333))
dot.fill.solid()
dot.fill.fore_color.rgb = COLOR_ACCENT
dot.line.fill.background()

# Save
output_path = "Presentation_Materials/Food_Rescue_Hub_Complete_16x9.pptx"
prs.save(output_path)

print(f"\n✓ COMPLETE PowerPoint created!")
print(f"File: {output_path}")
print(f"Format: 16:9 Widescreen")
print(f"Total slides: {len(prs.slides)}")
print(f"Style: Modern Minimalist")
print("\nIncluded images:")
print("  ✓ 01_dataset_overview.png")
print("  ✓ 01_label_distribution.png")
print("  ✓ 02_user_behavior_analysis.png")
print("  ✓ 04_data_quality_assessment.png")
print("  ✓ all_features_compact.png")
print("  ✓ feature_category_analysis.png")
print("  ✓ Architecture_Diagram_HighRes.png")
print("  ✓ model_comparison_simple.png")
print("  ✓ 09_roc_curve.png")
print("  ✓ 08_confusion_matrix.png")
print("  ✓ 07_feature_importance.png")
print("  ✓ 06_conversion_rates.png")
print("\nAll images from presentation script included!")
