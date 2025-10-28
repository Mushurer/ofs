import sqlite3
import csv
from io import StringIO, BytesIO
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, make_response
from werkzeug.security import check_password_hash, generate_password_hash
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')

DATABASE = 'ofs_responses.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            organization_name TEXT,
            contact_name TEXT NOT NULL,
            contact_email TEXT,
            contact_phone TEXT,
            pa1 INTEGER NOT NULL,
            pa2 INTEGER NOT NULL,
            pa3 INTEGER NOT NULL,
            da1 INTEGER NOT NULL,
            da2 INTEGER NOT NULL,
            da3 INTEGER NOT NULL,
            re1 INTEGER NOT NULL,
            re2 INTEGER NOT NULL,
            re3 INTEGER NOT NULL,
            sa1 INTEGER NOT NULL,
            sa2 INTEGER NOT NULL,
            sa3 INTEGER NOT NULL,
            pa_score REAL NOT NULL,
            da_score REAL NOT NULL,
            re_score REAL NOT NULL,
            sa_score REAL NOT NULL,
            ofs_score REAL NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS admin_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            response_id INTEGER,
            name TEXT NOT NULL,
            email TEXT,
            organization TEXT,
            rating INTEGER,
            comment TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (response_id) REFERENCES responses(id)
        )
    ''')

    admin_exists = conn.execute('SELECT COUNT(*) FROM admin_users WHERE username = ?', ('admin',)).fetchone()[0]
    if admin_exists == 0:
        password_hash = generate_password_hash('admin123')
        conn.execute('INSERT INTO admin_users (username, password_hash) VALUES (?, ?)', ('admin', password_hash))

    conn.commit()
    conn.close()

init_db()

def calculate_ofs(responses):
    pa_score = (responses['pa1'] + responses['pa2'] + responses['pa3']) / 3
    da_score = (responses['da1'] + responses['da2'] + responses['da3']) / 3
    re_score = (responses['re1'] + responses['re2'] + responses['re3']) / 3
    sa_score = (responses['sa1'] + responses['sa2'] + responses['sa3']) / 3

    pa_normalized = (pa_score - 1) / 4
    da_normalized = (da_score - 1) / 4
    re_normalized = (re_score - 1) / 4
    sa_normalized = (sa_score - 1) / 4

    ofs_score = (pa_normalized + da_normalized + re_normalized + sa_normalized) / 4

    return {
        'pa_score': pa_score,
        'da_score': da_score,
        're_score': re_score,
        'sa_score': sa_score,
        'pa_normalized': pa_normalized,
        'da_normalized': da_normalized,
        're_normalized': re_normalized,
        'sa_normalized': sa_normalized,
        'ofs_score': ofs_score
    }

def calculate_statistics(response_id):
    conn = get_db()
    current = conn.execute('SELECT * FROM responses WHERE id = ?', (response_id,)).fetchone()
    all_responses = conn.execute('SELECT ofs_score, pa_score, da_score, re_score, sa_score FROM responses').fetchall()
    conn.close()

    if not all_responses or len(all_responses) == 0:
        return None

    ofs_scores = [r['ofs_score'] for r in all_responses]
    pa_scores = [r['pa_score'] for r in all_responses]
    da_scores = [r['da_score'] for r in all_responses]
    re_scores = [r['re_score'] for r in all_responses]
    sa_scores = [r['sa_score'] for r in all_responses]

    percentile = (sum(1 for score in ofs_scores if score <= current['ofs_score']) / len(ofs_scores)) * 100

    stats = {
        'current_ofs': current['ofs_score'],
        'mean_ofs': np.mean(ofs_scores),
        'std_ofs': np.std(ofs_scores),
        'percentile': percentile,
        'total_responses': len(all_responses),
        'pa_mean': np.mean(pa_scores),
        'da_mean': np.mean(da_scores),
        're_mean': np.mean(re_scores),
        'sa_mean': np.mean(sa_scores),
        'gap_analysis': {
            'highest': max(current['pa_score'], current['da_score'], current['re_score'], current['sa_score']),
            'lowest': min(current['pa_score'], current['da_score'], current['re_score'], current['sa_score']),
            'range': max(current['pa_score'], current['da_score'], current['re_score'], current['sa_score']) - 
                     min(current['pa_score'], current['da_score'], current['re_score'], current['sa_score'])
        },
        'consistency': 1 - (np.std([current['pa_score'], current['da_score'], current['re_score'], current['sa_score']]) / 5)
    }

    return stats

def create_radar_chart(response):
    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(projection='polar'))

    categories = ['Process\nAdaptability', 'Decision-Making\nAgility', 
                  'Resource\nElasticity', 'Structural\nAdjustability']
    values = [response['pa_score'], response['da_score'], 
              response['re_score'], response['sa_score']]

    angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
    values += values[:1]
    angles += angles[:1]

    ax.plot(angles, values, 'o-', linewidth=2, color='#1976d2', label='Your Score')
    ax.fill(angles, values, alpha=0.25, color='#1976d2')
    ax.set_ylim(0, 5)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, size=9)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(['1', '2', '3', '4', '5'])
    ax.grid(True)
    ax.set_title('Construct Scores Radar Chart', size=12, weight='bold', pad=20)

    buf = BytesIO()
    plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    plt.close()
    return buf

def create_bar_chart(response, stats):
    fig, ax = plt.subplots(figsize=(8, 5))

    categories = ['PA', 'DA', 'RE', 'SA']
    your_scores = [response['pa_score'], response['da_score'], 
                   response['re_score'], response['sa_score']]
    avg_scores = [stats['pa_mean'], stats['da_mean'], 
                  stats['re_mean'], stats['sa_mean']]

    x = np.arange(len(categories))
    width = 0.35

    bars1 = ax.bar(x - width/2, your_scores, width, label='Your Organization', color='#1976d2')
    bars2 = ax.bar(x + width/2, avg_scores, width, label='Industry Average', color='#90caf9')

    ax.set_ylabel('Score (1-5)', fontweight='bold')
    ax.set_title('Your Scores vs Industry Average', fontweight='bold', fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.legend()
    ax.set_ylim(0, 5.5)
    ax.grid(axis='y', alpha=0.3)

    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}', ha='center', va='bottom', fontsize=9)

    buf = BytesIO()
    plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    plt.close()
    return buf

def create_ofs_gauge(ofs_score):
    fig, ax = plt.subplots(figsize=(8, 4))

    colors_map = ['#f44336', '#ff9800', '#ffc107', '#8bc34a', '#4caf50']
    labels = ['Low\n(0-0.2)', 'Limited\n(0.2-0.4)', 'Moderate\n(0.4-0.6)', 
              'Good\n(0.6-0.8)', 'Excellent\n(0.8-1.0)']

    wedges, texts = ax.pie([1, 1, 1, 1, 1], colors=colors_map, startangle=180,
                            counterclock=False, wedgeprops=dict(width=0.3))

    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-0.2, 1.2)

    angle = 180 - (ofs_score * 180)
    ax.annotate('', xy=(np.cos(np.radians(angle)) * 0.7, np.sin(np.radians(angle)) * 0.7),
                xytext=(0, 0), arrowprops=dict(arrowstyle='->', lw=3, color='black'))

    ax.text(0, -0.15, f'{ofs_score:.4f}', ha='center', fontsize=20, fontweight='bold')
    ax.text(0, -0.3, f'{ofs_score * 100:.1f}%', ha='center', fontsize=14)

    for i, (label, color) in enumerate(zip(labels, colors_map)):
        angle_mid = 180 - (i * 36 + 18)
        x = np.cos(np.radians(angle_mid)) * 1.15
        y = np.sin(np.radians(angle_mid)) * 1.15
        ax.text(x, y, label, ha='center', va='center', fontsize=8)

    ax.set_title('Your Organizational Flexibility Score (OFS)', fontweight='bold', fontsize=12, pad=20)

    buf = BytesIO()
    plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    plt.close()
    return buf

def generate_pdf_report(response_id):
    conn = get_db()
    response = conn.execute('SELECT * FROM responses WHERE id = ?', (response_id,)).fetchone()
    conn.close()

    if not response:
        return None

    stats = calculate_statistics(response_id)

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    story = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#1565c0'),
        spaceAfter=12,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )

    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#1976d2'),
        spaceAfter=10,
        spaceBefore=15,
        fontName='Helvetica-Bold'
    )

    normal_style = styles['Normal']

    story.append(Paragraph("Organizational Flexibility Score (OFS)", title_style))
    story.append(Paragraph("Detailed Assessment Report", styles['Heading2']))
    story.append(Spacer(1, 0.2*inch))

    org_name = response['organization_name'] if response['organization_name'] else "Anonymous Organization"
    info_data = [
        ['Organization:', org_name],
        ['Contact Person:', response['contact_name']],
        ['Assessment Date:', response['timestamp']],
        ['Report ID:', f"OFS-{response['id']:05d}"]
    ]

    info_table = Table(info_data, colWidths=[2*inch, 4*inch])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e3f2fd')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 0.3*inch))

    story.append(Paragraph("Overall Organizational Flexibility Score", heading_style))

    ofs_data = [
        ['Your OFS Score', 'Percentile Ranking', 'Industry Average'],
        [f"{response['ofs_score']:.4f} ({response['ofs_score']*100:.1f}%)", 
         f"{stats['percentile']:.1f}th percentile" if stats else 'N/A',
         f"{stats['mean_ofs']:.4f}" if stats else 'N/A']
    ]

    ofs_table = Table(ofs_data, colWidths=[2*inch, 2*inch, 2*inch])
    ofs_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976d2')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(ofs_table)
    story.append(Spacer(1, 0.2*inch))

    gauge_img = create_ofs_gauge(response['ofs_score'])
    story.append(Image(gauge_img, width=6*inch, height=3*inch))
    story.append(Spacer(1, 0.3*inch))

    story.append(Paragraph("Construct-Level Analysis", heading_style))

    construct_data = [
        ['Construct', 'Your Score', 'Industry Avg', 'Difference'],
        ['Process Adaptability (PA)', f"{response['pa_score']:.2f}",
         f"{stats['pa_mean']:.2f}" if stats else 'N/A',
         f"{response['pa_score'] - stats['pa_mean']:+.2f}" if stats else 'N/A'],
        ['Decision-Making Agility (DA)', f"{response['da_score']:.2f}",
         f"{stats['da_mean']:.2f}" if stats else 'N/A',
         f"{response['da_score'] - stats['da_mean']:+.2f}" if stats else 'N/A'],
        ['Resource Elasticity (RE)', f"{response['re_score']:.2f}",
         f"{stats['re_mean']:.2f}" if stats else 'N/A',
         f"{response['re_score'] - stats['re_mean']:+.2f}" if stats else 'N/A'],
        ['Structural Adjustability (SA)', f"{response['sa_score']:.2f}",
         f"{stats['sa_mean']:.2f}" if stats else 'N/A',
         f"{response['sa_score'] - stats['sa_mean']:+.2f}" if stats else 'N/A'],
    ]

    construct_table = Table(construct_data, colWidths=[2.5*inch, 1.2*inch, 1.2*inch, 1.2*inch])
    construct_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976d2')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('BACKGROUND', (0, 1), (0, -1), colors.HexColor('#e3f2fd')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (0, -1), 10),
    ]))
    story.append(construct_table)
    story.append(Spacer(1, 0.3*inch))

    radar_img = create_radar_chart(response)
    story.append(Image(radar_img, width=4.5*inch, height=4.5*inch))
    story.append(PageBreak())

    if stats:
        story.append(Paragraph("Comparative Benchmarking Analysis", heading_style))
        story.append(Image(create_bar_chart(response, stats), width=6*inch, height=3.75*inch))
        story.append(Spacer(1, 0.3*inch))

    story.append(Paragraph("Statistical Analysis & Key Metrics", heading_style))

    if stats:
        story.append(Paragraph("<b>1. Percentile Ranking Analysis</b>", ParagraphStyle('SubHeading', parent=normal_style, fontName='Helvetica-Bold', fontSize=11, spaceAfter=6)))
        story.append(Paragraph(f"Your organization scores in the <b>{stats['percentile']:.1f}th percentile</b>, meaning you score higher than {stats['percentile']:.1f}% of all assessed organizations.", normal_style))

        if stats['percentile'] >= 75:
            story.append(Paragraph("<i>Interpretation:</i> Your organization is in the top quartile, demonstrating superior flexibility compared to most peers.", normal_style))
        elif stats['percentile'] >= 50:
            story.append(Paragraph("<i>Interpretation:</i> Your organization performs above average, placing in the upper half of all assessed organizations.", normal_style))
        elif stats['percentile'] >= 25:
            story.append(Paragraph("<i>Interpretation:</i> Your organization is in the lower-middle range, with opportunities to improve relative to peers.", normal_style))
        else:
            story.append(Paragraph("<i>Interpretation:</i> Your organization is in the bottom quartile, suggesting significant improvement opportunities exist.", normal_style))
        story.append(Spacer(1, 0.15*inch))

        story.append(Paragraph("<b>2. Internal Consistency Analysis</b>", ParagraphStyle('SubHeading', parent=normal_style, fontName='Helvetica-Bold', fontSize=11, spaceAfter=6)))
        story.append(Paragraph(f"<b>Consistency Score: {stats['consistency']:.3f}</b> (Scale: 0-1, where 1 = perfectly balanced)", normal_style))
        story.append(Paragraph("This metric measures how balanced your scores are across all four constructs. Organizations with high consistency demonstrate well-rounded flexibility capabilities.", normal_style))

        if stats['consistency'] >= 0.85:
            story.append(Paragraph("<i>Interpretation:</i> Excellent balance across all flexibility dimensions. Your organization shows uniform strength.", normal_style))
        elif stats['consistency'] >= 0.70:
            story.append(Paragraph("<i>Interpretation:</i> Good balance with minor variations. Most constructs are developing at a similar pace.", normal_style))
        else:
            story.append(Paragraph("<i>Interpretation:</i> Significant variation exists. Focus on strengthening weaker constructs to achieve balanced flexibility.", normal_style))
        story.append(Spacer(1, 0.15*inch))

        story.append(Paragraph("<b>3. Construct Gap Analysis</b>", ParagraphStyle('SubHeading', parent=normal_style, fontName='Helvetica-Bold', fontSize=11, spaceAfter=6)))
        story.append(Paragraph(f"<b>Highest Score:</b> {stats['gap_analysis']['highest']:.2f} | <b>Lowest Score:</b> {stats['gap_analysis']['lowest']:.2f} | <b>Range:</b> {stats['gap_analysis']['range']:.2f}", normal_style))
        story.append(Paragraph("The range shows the difference between your strongest and weakest constructs. A smaller range (< 1.0) indicates balanced development, while a larger range (> 2.0) suggests uneven flexibility capabilities.", normal_style))
        story.append(Spacer(1, 0.15*inch))

        story.append(Paragraph("<b>4. Industry Benchmark Comparison</b>", ParagraphStyle('SubHeading', parent=normal_style, fontName='Helvetica-Bold', fontSize=11, spaceAfter=6)))
        story.append(Paragraph(f"<b>Sample Size:</b> {stats['total_responses']} organizations assessed", normal_style))
        story.append(Paragraph(f"<b>Industry Mean OFS:</b> {stats['mean_ofs']:.4f} ({stats['mean_ofs']*100:.1f}%)", normal_style))
        story.append(Paragraph(f"<b>Standard Deviation:</b> {stats['std_ofs']:.4f} (measures variation across organizations)", normal_style))
        story.append(Paragraph(f"<b>Your Deviation from Mean:</b> {(response['ofs_score'] - stats['mean_ofs']):.4f} ({((response['ofs_score'] - stats['mean_ofs'])/stats['mean_ofs']*100):+.1f}%)", normal_style))

        story.append(Spacer(1, 0.15*inch))
        story.append(Paragraph("<b>5. Construct-Level Benchmarking</b>", ParagraphStyle('SubHeading', parent=normal_style, fontName='Helvetica-Bold', fontSize=11, spaceAfter=6)))

        benchmark_data = [
            ['Construct', 'Your Score', 'Industry Avg', 'Difference', 'Status'],
        ]

        constructs_benchmark = [
            ('PA', response['pa_score'], stats['pa_mean']),
            ('DA', response['da_score'], stats['da_mean']),
            ('RE', response['re_score'], stats['re_mean']),
            ('SA', response['sa_score'], stats['sa_mean']),
        ]

        for name, your_score, avg_score in constructs_benchmark:
            diff = your_score - avg_score
            if diff >= 0.5:
                status = 'Above Avg'
            elif diff <= -0.5:
                status = 'Below Avg'
            else:
                status = 'Average'
            benchmark_data.append([name, f"{your_score:.2f}", f"{avg_score:.2f}", f"{diff:+.2f}", status])

        benchmark_table = Table(benchmark_data, colWidths=[1*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.2*inch])
        benchmark_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976d2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(benchmark_table)

    else:
        story.append(Paragraph("Statistical comparisons will be available once more organizations complete the assessment. Your individual scores and recommendations are still valid and actionable.", normal_style))

    story.append(Spacer(1, 0.3*inch))

    story.append(Paragraph("Understanding Your Scores", heading_style))

    explanations = [
        "<b>Process Adaptability (PA):</b> Measures your organization's ability to modify marketing and operational processes when new technologies are introduced. Higher scores indicate greater flexibility in workflow adaptation.",
        "<b>Decision-Making Agility (DA):</b> Evaluates how efficiently management makes timely decisions regarding technological changes. High scores reflect streamlined approval processes and empowered teams.",
        "<b>Resource Elasticity (RE):</b> Assesses your capacity to reallocate budget, staff, and time to support new AI projects. Strong scores suggest robust contingency resources for innovation.",
        "<b>Structural Adjustability (SA):</b> Examines the flexibility of your internal structure to reorganize for technology adoption. High scores indicate ease of forming cross-functional teams and role flexibility."
    ]

    for exp in explanations:
        story.append(Paragraph(exp, normal_style))
        story.append(Spacer(1, 0.1*inch))

    story.append(Spacer(1, 0.2*inch))

    story.append(Paragraph("Recommendations for Improvement", heading_style))

    constructs = [
        ('Process Adaptability', response['pa_score']),
        ('Decision-Making Agility', response['da_score']),
        ('Resource Elasticity', response['re_score']),
        ('Structural Adjustability', response['sa_score'])
    ]

    lowest_construct = min(constructs, key=lambda x: x[1])

    recommendations = {
        'Process Adaptability': "Consider implementing regular process review cycles, adopting agile methodologies, and creating process documentation that facilitates easier updates when new technologies are introduced.",
        'Decision-Making Agility': "Work on streamlining approval processes for technology initiatives, establish clear decision-making frameworks, and empower middle management to make technology-related decisions.",
        'Resource Elasticity': "Build dedicated innovation budgets, create resource reallocation protocols, and establish partnerships that provide flexible staffing options for new initiatives.",
        'Structural Adjustability': "Focus on developing matrix organizational structures, create cross-functional collaboration opportunities, and design job roles with built-in flexibility for new responsibilities."
    }

    story.append(Paragraph(f"<b>Priority Area:</b> Your lowest-scoring construct is {lowest_construct[0]} ({lowest_construct[1]:.2f}/5.00). We recommend focusing improvement efforts here:", normal_style))
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph(recommendations[lowest_construct[0]], normal_style))
    story.append(Spacer(1, 0.2*inch))

    story.append(Paragraph("About This Assessment", heading_style))
    story.append(Paragraph("This Organizational Flexibility Score (OFS) assessment was developed by Martin Mushure as part of academic research in Business Marketing Information Systems at the University of Zimbabwe. The model provides a Zimbabwean-contextualized framework for evaluating organizational readiness for AI adoption in the financial and fintech sectors.", normal_style))
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("The assessment uses a validated 12-item Likert scale instrument measuring four key constructs of organizational flexibility. Scores are normalized to a 0-1 scale where 0 represents no flexibility and 1 represents maximum flexibility.", normal_style))

    story.append(Spacer(1, 0.3*inch))
    footer_style = ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey)
    story.append(Paragraph(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | University of Zimbabwe | Business Marketing Information Systems", footer_style))

    doc.build(story)
    buffer.seek(0)
    return buffer

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/survey')
def survey():
    return render_template('survey.html')

@app.route('/submit_survey', methods=['POST'])
def submit_survey():
    try:
        responses = {
            'organization_name': request.form.get('organization_name', ''),
            'contact_name': request.form.get('contact_name'),
            'contact_email': request.form.get('contact_email', ''),
            'contact_phone': request.form.get('contact_phone', ''),
            'pa1': int(request.form.get('pa1')),
            'pa2': int(request.form.get('pa2')),
            'pa3': int(request.form.get('pa3')),
            'da1': int(request.form.get('da1')),
            'da2': int(request.form.get('da2')),
            'da3': int(request.form.get('da3')),
            're1': int(request.form.get('re1')),
            're2': int(request.form.get('re2')),
            're3': int(request.form.get('re3')),
            'sa1': int(request.form.get('sa1')),
            'sa2': int(request.form.get('sa2')),
            'sa3': int(request.form.get('sa3'))
        }

        scores = calculate_ofs(responses)

        conn = get_db()
        cursor = conn.execute('''
            INSERT INTO responses (
                organization_name, contact_name, contact_email, contact_phone,
                pa1, pa2, pa3, da1, da2, da3, re1, re2, re3, sa1, sa2, sa3,
                pa_score, da_score, re_score, sa_score, ofs_score
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            responses['organization_name'], responses['contact_name'], 
            responses['contact_email'], responses['contact_phone'],
            responses['pa1'], responses['pa2'], responses['pa3'],
            responses['da1'], responses['da2'], responses['da3'],
            responses['re1'], responses['re2'], responses['re3'],
            responses['sa1'], responses['sa2'], responses['sa3'],
            scores['pa_score'], scores['da_score'], scores['re_score'], 
            scores['sa_score'], scores['ofs_score']
        ))
        response_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return redirect(url_for('results', response_id=response_id))

    except Exception as e:
        flash(f'Error submitting survey: {str(e)}', 'error')
        return redirect(url_for('survey'))

@app.route('/results/<int:response_id>')
def results(response_id):
    conn = get_db()
    response = conn.execute('SELECT * FROM responses WHERE id = ?', (response_id,)).fetchone()
    conn.close()

    if not response:
        flash('Response not found', 'error')
        return redirect(url_for('index'))

    return render_template('results.html', response=response)

@app.route('/download_report/<int:response_id>')
def download_report(response_id):
    pdf_buffer = generate_pdf_report(response_id)

    if not pdf_buffer:
        flash('Report not found', 'error')
        return redirect(url_for('index'))

    conn = get_db()
    response = conn.execute('SELECT organization_name, id FROM responses WHERE id = ?', (response_id,)).fetchone()
    conn.close()

    org_name = response['organization_name'] if response['organization_name'] else 'Anonymous'
    org_name_clean = ''.join(c for c in org_name if c.isalnum() or c in (' ', '-', '_')).replace(' ', '_')

    filename = f"OFS_Report_{org_name_clean}_{response['id']:05d}.pdf"

    output = make_response(pdf_buffer.getvalue())
    output.headers['Content-Disposition'] = f'attachment; filename={filename}'
    output.headers['Content-type'] = 'application/pdf'

    return output

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        conn = get_db()
        user = conn.execute('SELECT * FROM admin_users WHERE username = ?', (username,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['admin_logged_in'] = True
            session['admin_username'] = username
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password', 'error')

    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    session.pop('admin_username', None)
    flash('Logged out successfully', 'success')
    return redirect(url_for('index'))

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin dashboard', 'error')
        return redirect(url_for('admin_login'))

    conn = get_db()
    responses = conn.execute('SELECT * FROM responses ORDER BY timestamp DESC').fetchall()
    conn.close()

    return render_template('admin_dashboard.html', responses=responses)

@app.route('/admin/export_csv')
def export_csv():
    if not session.get('admin_logged_in'):
        flash('Please log in to export data', 'error')
        return redirect(url_for('admin_login'))

    conn = get_db()
    responses = conn.execute('SELECT * FROM responses ORDER BY timestamp DESC').fetchall()
    conn.close()

    si = StringIO()
    writer = csv.writer(si)

    writer.writerow([
        'ID', 'Organization Name', 'Contact Name', 'Contact Email', 'Contact Phone',
        'PA1', 'PA2', 'PA3', 'DA1', 'DA2', 'DA3', 'RE1', 'RE2', 'RE3', 'SA1', 'SA2', 'SA3',
        'PA Score (1-5)', 'DA Score (1-5)', 'RE Score (1-5)', 'SA Score (1-5)', 
        'OFS Score (0-1)', 'Timestamp'
    ])

    for response in responses:
        writer.writerow([
            response['id'], response['organization_name'], response['contact_name'],
            response['contact_email'], response['contact_phone'],
            response['pa1'], response['pa2'], response['pa3'],
            response['da1'], response['da2'], response['da3'],
            response['re1'], response['re2'], response['re3'],
            response['sa1'], response['sa2'], response['sa3'],
            f"{response['pa_score']:.2f}", f"{response['da_score']:.2f}",
            f"{response['re_score']:.2f}", f"{response['sa_score']:.2f}",
            f"{response['ofs_score']:.4f}", response['timestamp']
        ])

    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = f"attachment; filename=ofs_responses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    output.headers["Content-type"] = "text/csv"

    return output

@app.route('/feedback')
def view_feedback():
    conn = get_db()
    feedback = conn.execute('SELECT * FROM feedback ORDER BY timestamp DESC').fetchall()
    conn.close()
    return render_template('feedback.html', feedback=feedback)

@app.route('/submit_feedback/<int:response_id>', methods=['POST'])
def submit_feedback(response_id):
    try:
        name = request.form.get('name')
        email = request.form.get('email')
        organization = request.form.get('organization')
        rating = int(request.form.get('rating'))
        comment = request.form.get('comment')

        if not name or not comment or rating is None:
            flash('Name, comment, and rating are required.', 'error')
            return redirect(url_for('results', response_id=response_id))

        conn = get_db()
        conn.execute('''
            INSERT INTO feedback (response_id, name, email, organization, rating, comment)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (response_id, name, email, organization, rating, comment))
        conn.commit()
        conn.close()

        flash('Thank you for your feedback!', 'success')
        return redirect(url_for('results', response_id=response_id))

    except Exception as e:
        flash(f'Error submitting feedback: {str(e)}', 'error')
        return redirect(url_for('results', response_id=response_id))

@app.route('/admin/feedback')
def admin_feedback():
    if not session.get('admin_logged_in'):
        flash('Please log in to view feedback', 'error')
        return redirect(url_for('admin_login'))

    conn = get_db()
    feedback_entries = conn.execute('SELECT * FROM feedback ORDER BY timestamp DESC').fetchall()
    conn.close()

    return render_template('admin_feedback.html', feedback_entries=feedback_entries)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)