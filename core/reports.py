from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm

def analysis_pdf(name,result,target=""):
    out=BytesIO()
    doc=SimpleDocTemplate(out,pagesize=A4,leftMargin=17*mm,rightMargin=17*mm,topMargin=16*mm,bottomMargin=16*mm)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Brand",parent=styles["Title"],fontSize=21,textColor=colors.HexColor("#285c4d"),spaceAfter=4))
    story=[Paragraph("CareerCompass",styles["Brand"]),Paragraph("Resume intelligence report",styles["Heading2"]),Spacer(1,8)]
    story += [Paragraph(f"<b>Candidate:</b> {name}",styles["BodyText"]),Paragraph(f"<b>Target role:</b> {target or 'Not specified'}",styles["BodyText"]),Spacer(1,10)]
    for heading,body in [("Summary",result.get("summary","")),("Detected skills",", ".join(result.get("skills",[]))),("Skills to strengthen",", ".join(result.get("missing_skills",[])))]:
        story += [Paragraph(heading,styles["Heading2"]),Paragraph(body or "Not available",styles["BodyText"]),Spacer(1,7)]
    story.append(Paragraph("Recommended career directions",styles["Heading2"]))
    rows=[["Career path","Alignment","Core skill gaps"]]
    for r in result.get("recommended_roles",[]): rows.append([r["title"],r["match"],", ".join(r["gaps"][:5])])
    t=Table(rows,colWidths=[48*mm,32*mm,90*mm],repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#eaf2ee")),("GRID",(0,0),(-1,-1),.4,colors.HexColor("#cbd3d0")),("VALIGN",(0,0),(-1,-1),"TOP"),("FONTSIZE",(0,0),(-1,-1),8),("PADDING",(0,0),(-1,-1),6)]))
    story += [t,Spacer(1,12),Paragraph("Disclaimer",styles["Heading2"]),Paragraph("Career alignment is an estimate based on available profile information. It is not a hiring probability, aptitude test or guarantee of employment. Verify recommendations against current job descriptions.",styles["BodyText"])]
    doc.build(story)
    return out.getvalue()
