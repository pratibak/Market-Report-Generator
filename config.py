# config.py

import os
import logging
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(filename)s - %(funcName)s - %(lineno)d - %(thread)d - %(message)s',
    handlers=[
        logging.FileHandler('config.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

logger.info("Loading configuration and environment variables")

load_dotenv()

logger.info("Environment variables loaded successfully")

# API Keys
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
EXA_API_KEY = os.getenv('EXA_API_KEY')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
PARALLEL_API_KEY = os.getenv('PARALLEL_API_KEY')

logger.info("API keys loaded from environment variables")

# Style Guidelines - Users can edit these
STYLE_GUIDELINES = """
{{BASE_VALUE}}	Current market value 
{{CAGR}}	CAGR (number only)
{{CURRENCY}}	Currency (USD etc)
{{FORECAST_VALUE}}	Forecast market value
{{PRICE_UNIT}}	Price unit (Tons etc)
{{BASE_YEAR}}	current year - 2025
{{HISTORICAL_PERIOD_START}} - 2019
{{HISTORICAL_PERIOD_END}}	- 2024
{{FORECAST_PERIOD_START}}	- 2025
{{FORECAST_PERIOD_END}} - 2034

The [MARKET NAME] market was valued at {{CURRENCY}} {{BASE_VALUE}} {{PRICE_UNIT}} in {{BASE_YEAR}}. The market is expected to grow at a CAGR of {{CAGR}}% during the forecast period of {{FORECAST_PERIOD_START}}-{{FORECAST_PERIOD_END}} to reach a value of {{CURRENCY}} {{FORECAST_VALUE}} {{PRICE_UNIT}} by {{FORECAST_PERIOD_END}}. [KEY MARKET DRIVER STATEMENT - 1-2 sentences explaining main growth driver]. 

**Market Size and Forecast:**
Market Size in {{BASE_YEAR}}: {{CURRENCY}} {{BASE_VALUE}} {{PRICE_UNIT}}
Projected Market Size in {{FORECAST_PERIOD_END}}: {{CURRENCY}} {{FORECAST_VALUE}} {{PRICE_UNIT}}
CAGR from {{FORECAST_PERIOD_START}} to {{FORECAST_PERIOD_END}}: {{CAGR}}%
Dominant Regional Market: [REGION NAME]

[MARKET TRANSFORMATION PARAGRAPH - One transformative shift paragraph describing industry adoption, including specific statistics like "76% of firms investing" and real-world process applications. 4-5 sentences.] (no heading needed)

[GOVERNMENT INITIATIVES PARAGRAPH - Government alignment paragraph covering 2-3 countries with specific funding amounts and program names. Include EUR/USD amounts and policy initiatives. 4-5 sentences.] (no heading needed)

[SECTOR-SPECIFIC ADOPTION PARAGRAPH - Industry-specific examples with measurable impact. Include 2-3 company examples with specific percentage improvements or cost reductions. 3-4 sentences.] (no heading needed)

**CAGR TABLE FORMAT**
Segment	Category	CAGR ({{FORECAST_PERIOD_START}}-{{FORECAST_PERIOD_END}})
Regional	[REGION 1]	[X.X]%
Regional	[REGION 2]	[X.X]%
Regional	[REGION 3]	[X.X]%
By Application	[APPLICATION 1]	[X.X]%
By Application	[APPLICATION 2]	[X.X]%
By Enterprise Size	[ENTERPRISE TYPE 1]	[X.X]%
By Enterprise Size	[ENTERPRISE TYPE 2]	[X.X]%
By Solution	[SOLUTION TYPE 1]	[X.X]%
By Solution	[SOLUTION TYPE 2]	[X.X]%

**Key Trends and Recent Developments**

**[TREND NAME]: [Month, year of the trend (eg, March 2024)]**
[DESCRIPTION OF RECENT TREND/DEVELOPMENT - Include company names, specific technologies, events, or product launches. 2-3 sentences.]

**[TREND NAME]: [Month, year of the trend]**
[DESCRIPTION OF RECENT TREND/DEVELOPMENT - Include partnerships, acquisitions, or technology launches. 2-3 sentences.]

**[TREND NAME]: [Month, year of the trend]**
[DESCRIPTION OF RECENT TREND/DEVELOPMENT - Include industry initiatives, consortiums, or platform launches. 2-3 sentences.]

**[TREND NAME]: [Month, year of the trend]**
[DESCRIPTION OF RECENT TREND/DEVELOPMENT - Include company-specific innovations or market entries. 2-3 sentences.]

**[DEVELOPMENT THEME]: [Month, year of the development]**
[DETAILED DEVELOPMENT DESCRIPTION - Include specific examples, company initiatives, funding amounts, and market impact. Cover integration trends, government programs, and measurable outcomes. 4-6 sentences.]

**[DEVELOPMENT THEME]: [Month, year  of the development]**
[DETAILED DEVELOPMENT DESCRIPTION - Include specific company examples, cost reductions, platform launches, and industry applications. Cover product development trends and competitive advantages. 4-6 sentences.]

**[DEVELOPMENT THEME]: [Month, year  of the development]**
[DETAILED DEVELOPMENT DESCRIPTION - Include security aspects, threat statistics, government guidelines, and compliance requirements. Cover risk mitigation and operational integration. 4-5 sentences.]

**[DEVELOPMENT THEME]: [Month, year of the development]**
[DETAILED DEVELOPMENT DESCRIPTION - Include cloud platform examples, democratization trends, subscription models, and SME accessibility. Cover cost barriers and infrastructure benefits. 3-4 sentences.]

**[DEVELOPMENT THEME]: [Month, year of the development]**
[DETAILED DEVELOPMENT DESCRIPTION - Include regulatory mandates, sustainability requirements, compliance strategies, and ESG implications. Cover environmental regulations and future-ready manufacturing. 4-5 sentences.]


**[Market Name] Industry Segmentation**
The EMR’s report titled “India Air-Cooled Heat Exchangers Market Report and Forecast {{FORECAST_PERIOD_START}}-{{FORECAST_PERIOD_END}}” offers a detailed analysis of the market based on the following segments:

**Market Breakup by [SEGMENT NAME]**

[CATEGORY 1]
[CATEGORY 2]
[CATEGORY 3]

Key Insight: [DETAILED INSIGHT PARAGRAPH - Explain dominant categories, growth drivers, adoption patterns, and specific industry applications. Cover both leading and emerging segments with specific reasoning. 4-6 sentences.]

**Market Breakup by [SEGMENT NAME]**

[CATEGORY 1]
[CATEGORY 2]

Key Insight: [DETAILED INSIGHT PARAGRAPH - Explain enterprise size dynamics, financial capabilities, technology adoption patterns, and government support programs. Cover both large enterprises and SME growth factors. 4-5 sentences.]

**Market Breakup by [SEGMENT NAME]**

[CATEGORY 1]
[CATEGORY 2]
[CATEGORY 3]
[CATEGORY 4]

Key Insight: [DETAILED INSIGHT PARAGRAPH - Explain application dominance, growth rates, industry-specific uses, and technology integration trends. Cover both established and emerging applications. 3-4 sentences.]

**Market Breakup by [SEGMENT NAME]**

[REGION 1]
[REGION 2]
[REGION 3]
[REGION 4]
[REGION 5]

Key Insight: [DETAILED INSIGHT PARAGRAPH - Explain regional dominance, growth patterns, government initiatives, and industrial diversification strategies. Cover mature and emerging markets. 3-4 sentences.]

**[Market Name] Market Share**

**By [segment], [dominant category] dominates the market due to [primary reason]**

[DOMINANT CATEGORY PARAGRAPH - Explain market dominance with specific applications, compatibility factors, enterprise integration, and demand drivers. Include software/hardware aspects and platform connectivity. 4-5 sentences.]

[SECONDARY CATEGORY PARAGRAPH - Explain growth of secondary categories, service requirements, expert guidance needs, and implementation support. Include customization and training aspects. 3-4 sentences.]

[PROCESS/SOLUTION BREAKDOWN PARAGRAPH - Explain discrete vs continuous processes, industry applications, complexity factors, and optimization benefits. Include automotive, aerospace, chemicals, energy sectors. 4-5 sentences.]

**By [segment], [dominant category] hold the dominant share due to [primary reason]**

[LARGE ENTERPRISE PARAGRAPH - Explain dominance through R&D capabilities, capital deployment, government programs, and partnership advantages. Include specific company examples and bespoke solutions. 4-5 sentences.]

[SME GROWTH PARAGRAPH - Explain SME adoption through cloud platforms, government grants, simplified solutions, and IoT integration. Include specific programs and modular licensing. 4-5 sentences.]

**By [segment], [dominant application] accounts for the largest share due to [primary reason]**

[DOMINANT APPLICATION PARAGRAPH - Explain primary application dominance, industry usage, failure prevention, and tool integration. Include AI enhancement and continuous operations impact. 3-4 sentences.]

[FASTEST GROWING APPLICATION PARAGRAPH - Explain rapid growth drivers, innovation cycles, virtual prototyping benefits, and development timeline reduction. Include platform examples and collaboration features. 4-5 sentences.]

**[Market Name] Market Regional Analysis**

[Dominant region] secures the leading position in the market due to [primary reasons]

[REGIONAL DOMINANCE PARAGRAPH - Explain early adoption, government programs, established ecosystem, and sector-specific applications. Include defense, aerospace, and integration advantages. 3-4 sentences.]

[Fastest growing region] represents the fastest-growing regional [market name] market, powered by [growth drivers]

[FASTEST GROWING REGION PARAGRAPH - Explain automation trends, manufacturing growth, policy support, and national initiatives. Include specific country programs and digitalization drives. 4-5 sentences.]

**Competitive Landscape**

[COMPREHENSIVE DESCRIPTION - Cover industry focus areas, innovation trends, key opportunities, integration strategies, security considerations, partnership trends, regional customization, and business model evolution. Include specific sectors and service models. 6-8 sentences in 2 paragraphs .]

**[COMPANY 1 NAME]**
[COMPANY 1 PROFILE - Founded year, headquarters location, key products/services, target industries, competitive advantages, and specific platform names. 3-4 sentences.]

**[COMPANY 2 NAME]**
[COMPANY 2 PROFILE - Founded year, headquarters location, key products/services, target industries, competitive advantages, and specific platform names. 3-4 sentences.]

**[COMPANY 3 NAME]**
[COMPANY 3 PROFILE - Founded year, headquarters location, key products/services, target industries, competitive advantages, and specific platform names. 3-4 sentences.]

**[COMPANY 4  NAME]**
[COMPANY 4 PROFILE - Founded year, headquarters location, key products/services, target industries, competitive advantages, and market influence. 3-4 sentences.]

Other key players in the market are [LIST OF OTHER KEY PLAYERS], among others.

**Key Highlights of the [Market Name] Market Report:**
Accurate forecasts through {{FORECAST_PERIOD_END}} based on historical performance and emerging adoption trends.
Highlights innovations like [SPECIFIC INNOVATIONS AND TECHNOLOGIES].
Profiles key domestic and global players with detailed competitive positioning.
Maps regional hotspots driving demand, including [SPECIFIC REGIONAL FACTORS].
Offers investment-focused analysis tailored for long-term [INDUSTRY] transformation strategies.

**Why Rely on Expert Market Research?**
Backed by analysts with proven expertise in [INDUSTRY/TECHNOLOGY] domains.
Delivers customized, insight-driven intelligence aligned to your specific business goals.
Employs a robust methodology combining expert interviews and verified secondary sources.
Provides strategic insights supported by advanced analytics for confident decision-making.

**Call to Action**
Explore the latest trends shaping the [MARKET NAME] market {{FORECAST_PERIOD_START}}-{{FORECAST_PERIOD_END}} with our in-depth report. Gain strategic insights, future forecasts, and key market developments that can help you stay competitive. Download a free sample report or contact our team for customized consultation on [MARKET NAME] market trends {{FORECAST_PERIOD_START}}.


**FAQ**

Q1: How big is the [MARKET NAME] market?
A1: In {{BASE_YEAR}}, the [MARKET NAME] market reached an approximate value of {{CURRENCY}} {{BASE_VALUE}} {{PRICE_UNIT}}.

Q2: What is the growth rate of the [MARKET NAME] market?
A2: The market is projected to grow at a CAGR of {{CAGR}}% between {{FORECAST_PERIOD_START}} and {{FORECAST_PERIOD_END}}.

Q3: Who are the key players in the [MARKET NAME] market?
A3: The key players in the market include [LIST OF KEY PLAYERS], among others.

Q4: What are the key strategies driving the [MARKET NAME] market?
A4: [DESCRIBE KEY MARKET STRATEGIES - investment areas, business models, partnerships, expansion strategies, and localization efforts]

Q5: What are the key challenges faced by [MARKET NAME] companies?
A5: [DESCRIBE KEY CHALLENGES - cost barriers, technical issues, skill gaps, infrastructure limitations, and regulatory concerns]

Q6: Which region dominates the [MARKET NAME] market?
A6: [DOMINANT REGION] holds the largest market share due to [PRIMARY REASONS FOR DOMINANCE].

Q7: What is the fastest-growing application segment in the [MARKET NAME] market?
A7: [FASTEST GROWING APPLICATION] is the fastest-growing application segment, projected to grow at a CAGR of [X.X]% during the forecast period.

Q8: What are the main drivers of growth in the [MARKET NAME] market?
A8: [LIST MAIN GROWTH DRIVERS - technology adoption, industry transformation, government initiatives, cost benefits, etc.]

Q9: What trends are shaping the future of the [MARKET NAME] market?
A9: [DESCRIBE FUTURE TRENDS - emerging technologies, integration patterns, new applications, regulatory developments]

Q10: How is the [MARKET NAME] market segmented?
A10: The market is segmented by [SEGMENTATION CRITERIA] including [LIST MAIN SEGMENTS AND CATEGORIES].

[Additional FAQs can be added up to Q20 following the same format]

NOTES:
Only those given in between ** has to be in bold
You can add up to 20 segments in market segmentation
You can fill in details of only 4 competitors maximum
You can add up to 20 FAQs
Simply create a table in the "Table" sub section to add a table to the website
All START/END markers must be exactly as shown
{{VARIABLE}} format indicates dynamic content insertion points
[PLACEHOLDER] format indicates content to be customized per report
Do not use currency symbol, use codes like USD, INR
"""

BLOG_STYLE_GUIDELINES = """
Opening Paragraph (No “Introduction” Heading)
Start with a compelling hook — a timely stat, news event, or question.
Introduce the topic’s relevance in today’s context (e.g., climate urgency, tech disruption, shifting regulations).
Frame the key challenge or transformation underway.
Clearly state what the reader will gain — “This article explores…” or “In the following sections, we’ll cover…”

The Challenge at Hand
• Present hard data or examples to quantify the issue
• Explain why the status quo is unsustainable, inefficient, or high-risk
• Highlight regional or global implications — social, environmental, economic

Shifts Already Underway
• Describe industry or behavioural responses (e.g., digitalisation, circularity, decarbonisation)
• Mention any regulatory, tech, or consumer shifts gaining momentum
• Add real-world examples or mini-case studies (optional but impactful)

Solutions in Focus
Break into thematic sub-headings (as needed):

Circular Economy & Design
• What the solution involves (brief)
• A real-world example or best practice
• Measurable benefits (e.g., emissions saved, ROI, adoption rates)

Waste Reduction & Resource Optimisation
• What the solution involves (brief)
• A real-world example or best practice
• Measurable benefits (e.g., emissions saved, ROI, adoption rates)

Sustainable Materials & Packaging
• What the solution involves (brief)
• A real-world example or best practice
• Measurable benefits (e.g., emissions saved, ROI, adoption rates)

Energy-Efficient Practices
• What the solution involves (brief)
• A real-world example or best practice
• Measurable benefits (e.g., emissions saved, ROI, adoption rates)

Digital Innovation & Automation
• What the solution involves (brief)
• A real-world example or best practice
• Measurable benefits (e.g., emissions saved, ROI, adoption rates)

Tools & Frameworks
Introduce useful systems that organisations or individuals can apply:
• Life Cycle Assessment (LCA)
• Carbon or Water Footprint Tracking
• Sustainability Certifications (e.g., LEED, B Corp, FSC)
Briefly explain each and give tips for adoption or integration into strategy.

Barriers and Trade-Offs
• Discuss real-world implementation challenges (e.g., cost, awareness, supply chains)
• Offer practical ideas to address or navigate these issues
• Stress the importance of cross-sector collaboration, policy support, and education

What the Future Holds
• Explore emerging innovations or business models
• Highlight market forecasts or regulatory changes that will shape the space
• Outline long-term benefits (e.g., resilience, brand value, global competitiveness)

Closing Paragraph (No “Conclusion” Heading)
• Summarise the key message in one or two sentences
• Reinforce why acting now matters (sustainability, opportunity, risk mitigation)
• End with a clear call to action:
“Start by reviewing your supply chain…”
“Support industry-wide frameworks…”
“Explore sustainable partners or tools…”
Do not use bullets in the blog- make headings and paragraphs
Mention the years for the developments and news
Do not mention 'closing paragraph' , 'opening paragraph'
must be arranged properly in bullets
"""

PRESS_RELEASE_STYLE_GUIDELINES = """
Headline Templates
[Market Name] to Grow at a CAGR of [CAGR]% During [Forecast Years], Aided by [Key Growth Driver]
[Market Name] Set to Expand at [CAGR]% CAGR During [Forecast Years]

Opening Paragraph
According to a new report by Expert Market Research titled, ‘[Full Report Title]’, the market is projected to reach about USD [Market Size Base Year] in [Base Year]. The market is further expected to grow at a CAGR of [CAGR]% in the forecast period of [Forecast Years], reaching a value of around USD [Forecast Market Size] by [End Year].
[Definition of the market/product or technology], [simple explanation], [plays a crucial role in] [what it enables]. This technology is especially beneficial in [problem it solves or value it adds].

Market Drivers
The [Market Name] is being driven by [two or more driving factors: e.g., technological innovations, growing demand, changing regulations, etc.]. Additionally, [mention a key trend or use case].
The market is also supported by [secondary factors like cost reduction, regulatory support, etc.].

Market Data Table
Figure: [Relevant Chart or Table Title]
| Region | [Metric 1] (%) | [Metric 2] (%) |
|--------|----------------|----------------|
| World | XX | XX |
| [Region 1] | XX | XX |
| [Region 2] | XX | XX |
| … | … | … |

Notable Developments
In [Month, Year], [Company Name] announced [major development: launch/partnership/acquisition/etc.], aimed at [goal/purpose]. The event took place at [location], with [notable attendees or outcomes].

Market Breakup by:
• Component: [e.g., hardware, software, services]
• Platform: [e.g., LEO satellite, GEO satellite, etc.]
• Application: [e.g., URLLC, eMBB, mMTC]
• Location: [e.g., urban, rural, remote, isolated]
• End Use Industry: [e.g., aerospace, maritime, defense, government]
• Region: [e.g., North America, Europe, Asia Pacific, Latin America, Middle East & Africa]

Key Findings of the Report:
• [Finding 1: Market definition or use-case significance]
• [Finding 2: Demand-side or tech driver]
• [Finding 3: Market trend or integration insight]
• [Finding 4: Regional insight or disparity]
• [Finding 5: Industry adoption or economic angle]

Key Offerings of the Report:
• Market overview and trends for periods ([Historical Years]) and ([Forecast Years])
• Market segmentation and historical/forecast analysis by:
Component
Platform
Application
Location
End Use Industry

Region
• Insights into demand trends, pricing indicators, SWOT analysis, and Porter’s Five Forces
• Evaluation of market share, capacity, and recent developments (M&A, expansions, etc.)

Major Players in the Market:
• [Company 1]
• [Company 2]
• [Company 3]
• Amongst others

Note: You can modify the sentences, do not use the same exact sentence.
"""

TOC_GUIDELINES = """

Table Of Contents

01 Executive Summary
1.1   Market Size 2024-2025
1.2   Market Growth 2025(F)-2034(F)
1.3   Key Demand Drivers
1.4   Key Players and Competitive Structure
1.5   Industry Best Practices
1.6   Recent Trends and Developments
1.7   Industry Outlook

02 Market Overview and Stakeholder Insights
2.1   Market Trends
2.2   Key Verticals
2.3   Key Regions/Countries
2.4   Supplier Power
2.5   Buyer Power
2.6   Key Market Opportunities and Risks
2.7   Key Initiatives by Stakeholders

03 Economic Summary
3.1   GDP Outlook
3.2   GDP Per Capita Growth
3.3   Inflation Trends
3.4   Democracy Index
3.5   Gross Public Debt Ratios
3.6   Balance of Payment (BoP) Position
3.7   Population Outlook
3.8   Urbanisation Trends

04 Country Risk Profiles
4.1   Country Risk
4.2   Business Climate

05 [Market Name] Market Analysis
5.1   Key Industry Highlights
5.2    [Market Name] Historical Market (2018-2024)
5.3    [Market Name] Market Forecast (2025-2034)
5.4    [Market Name] Market by [Primary Segmentation]
5.4.1   [Segment 1]
5.4.1.1   Historical Trend (2018-2024)
5.4.1.2   Forecast Trend (2025-2034)
5.4.2   [Segment 2]
5.4.2.1   Historical Trend (2018-2024)
5.4.2.2   Forecast Trend (2025-2034)
5.5    [Market Name] Market by [Secondary Segmentation]
5.5.1   [Sub-segment 1]
5.5.1.1   Historical Trend (2018-2024)
5.5.1.2   Forecast Trend (2025-2034)
5.5.2   [Sub-segment 2]
5.5.2.1   Historical Trend (2018-2024)
5.5.2.2   Forecast Trend (2025-2034)
5.6    [Market Name] Market by Industry Vertical
5.6.1   [Vertical 1]
5.6.1.1   Historical Trend (2018-2024)
5.6.1.2   Forecast Trend (2025-2034)
5.6.2   [Vertical 2]
5.6.2.1   Historical Trend (2018-2024)
5.6.2.2   Forecast Trend (2025-2034)
5.7   [Market Name] Market by Region
5.7.1   North America
5.7.1.1   Historical Trend (2018-2024)
5.7.1.2   Forecast Trend (2025-2034)
5.7.2   Europe
5.7.2.1   Historical Trend (2018-2024)
5.7.2.2   Forecast Trend (2025-2034)
5.7.3   Asia Pacific
5.7.3.1   Historical Trend (2018-2024)
5.7.3.2   Forecast Trend (2025-2034)
5.7.4   Latin America
5.7.4.1   Historical Trend (2018-2024)
5.7.4.2   Forecast Trend (2025-2034)
5.7.5   Middle East and Africa
5.7.5.1   Historical Trend (2018-2024)
5.7.5.2   Forecast Trend (2025-2034)

06 North America [Market Name] Market Analysis
6.1   United States of America
6.1.1   Historical Trend (2018-2024)
6.1.2   Forecast Trend (2025-2034)
6.2   Canada
6.2.1   Historical Trend (2018-2024)
6.2.2   Forecast Trend (2025-2034)

07 Europe [Market Name] Market Analysis
7.1   United Kingdom
7.1.1   Historical Trend (2018-2024)
7.1.2   Forecast Trend (2025-2034)
7.2   Germany
7.2.1   Historical Trend (2018-2024)
7.2.2   Forecast Trend (2025-2034)
7.3   France
7.3.1   Historical Trend (2018-2024)
7.3.2   Forecast Trend (2025-2034)
7.4   Italy
7.4.1   Historical Trend (2018-2024)
7.4.2   Forecast Trend (2025-2034)
7.5   Others

08 Asia Pacific [Market Name] Market Analysis
8.1   China
8.1.1   Historical Trend (2018-2024)
8.1.2   Forecast Trend (2025-2034)
8.2   Japan
8.2.1   Historical Trend (2018-2024)
8.2.2   Forecast Trend (2025-2034)
8.3   India
8.3.1   Historical Trend (2018-2024)
8.3.2   Forecast Trend (2025-2034)
8.4   ASEAN
8.4.1   Historical Trend (2018-2024)
8.4.2   Forecast Trend (2025-2034)
8.5   Australia
8.5.1   Historical Trend (2018-2024)
8.5.2   Forecast Trend (2025-2034)
8.6   Others

09 Latin America [Market Name] Market Analysis
9.1   Brazil
9.1.1   Historical Trend (2018-2024)
9.1.2   Forecast Trend (2025-2034)
9.2   Argentina
9.2.1   Historical Trend (2018-2024)
9.2.2   Forecast Trend (2025-2034)
9.3   Mexico
9.3.1   Historical Trend (2018-2024)
9.3.2   Forecast Trend (2025-2034)
9.4   Others

10 Middle East and Africa [Market Name] Market Analysis
10.1   Saudi Arabia
10.1.1   Historical Trend (2018-2024)
10.1.2   Forecast Trend (2025-2034)
10.2   United Arab Emirates
10.2.1   Historical Trend (2018-2024)
10.2.2   Forecast Trend (2025-2034)
10.3   Nigeria
10.3.1   Historical Trend (2018-2024)
10.3.2   Forecast Trend (2025-2034)
10.4   South Africa
10.4.1   Historical Trend (2018-2024)
10.4.2   Forecast Trend (2025-2034)
10.5   Others

11 Market Dynamics
11.1   SWOT Analysis
11.1.1   Strengths
11.1.2   Weaknesses
11.1.3   Opportunities
11.1.4   Threats
11.2   Porter's Five Forces Analysis
11.2.1   Supplier's Power
11.2.2   Buyer's Power
11.2.3   Threat of New Entrants
11.2.4   Degree of Rivalry
11.2.5   Threat of Substitutes
11.3   Key Indicators of Demand
11.4   Key Indicators of Price

12 Value Chain Analysis
12.1   Key Stakeholders
12.2   Stages in the Value Chain

13 Competitive Landscape
13.1   Supplier Selection
13.2   Key Global Players
13.3   Key Regional Players
13.4   Key Player Strategies
13.5   Company Profile
13.5.1   [Company 1]
13.5.1.1   Company Overview
13.5.1.2   Product Portfolio
13.5.1.3   Demographic Reach and Achievements
13.5.1.4   Certifications
13.5.2   [Company 2]
13.5.2.1   Company Overview
13.5.2.2   Product Portfolio
13.5.2.3   Demographic Reach and Achievements
13.5.2.4   Certifications
13.5.3   [Company 3]
13.5.3.1   Company Overview
13.5.3.2   Product Portfolio
13.5.3.3   Demographic Reach and Achievements
13.5.3.4   Certifications
13.5.4   [Company 4]
13.5.4.1   Company Overview
13.5.4.2   Product Portfolio
13.5.4.3   Demographic Reach and Achievements
13.5.4.4   Certifications
13.5.5   Others


## Customization Notes
- Replace `[Market Name]` with the actual market name
- Replace `[Primary Segmentation]`, `[Secondary Segmentation]` with actual segmentation variables
- Replace `[Segment 1]`, `[Segment 2]`, etc. with actual segment names
- Replace `[Vertical 1]`, `[Vertical 2]`, etc. with actual industry verticals
- Replace `[Company 1]`, `[Company 2]`, etc. with actual company names
- For regional reports, adjust the regional sections accordingly
- Avoid text present in brackets
"""

ABOUT_US = """
Expert Market Research (EMR) is a leading market research and business intelligence company, ensuring its clients remain at the vanguard of their industries by providing them with exhaustive and actionable market data through its syndicated and custom market reports, covering over 15 major industry domains. The company’s expansive and ever-growing database of reports, which are constantly updated, includes reports from industry verticals like chemicals and materials, food and beverages, energy and mining, technology and media, consumer goods, pharmaceuticals, agriculture, and packaging.
EMR leverages its state-of-the-art technological and analytical tools, along with the expertise of its highly skilled team of over a 100 analysts and more than 3000 consultants, to help its clients, ranging from Fortune 1000 companies to small and medium sized enterprises, easily grasp the expansive industry data and help them in formulating market and business strategies, which ensure that they remain ahead of the curve.
Contact Us
Expert Market Research
• Website:  www.expertmarketresearch.com
• Email:  sales@expertmarketresearch.com
• US & Canada Phone: +1-415-325-5166
• UK Phone: +44-702-402-5790
"""

# Default domains to exclude (SEO farm domains)
DEFAULT_EXCLUDE_DOMAINS = [
    'mordorintelligence.com', 'prnewswire.com', 'gminsights.com', 'researchnester.com', 
'marketsandmarkets.com', 'dataintelo.com', 'marketresearch.com', 'expertmarketresearch.com', 
'maximizemarketresearch.com', 'alliedmarketresearch.com', 'verifiedmarketresearch.com', 
'theinsightpartners.com', 'CognitiveMarketresearch.com', 'persistencemarketresearch.com'
]

# Minimum content length for filtering
MIN_CONTENT_LENGTH = 300

# TODO: Initialize model clients here 