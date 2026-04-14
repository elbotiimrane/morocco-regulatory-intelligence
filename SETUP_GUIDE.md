# Morocco Regulatory Intelligence Platform
## Setup & Usage Guide

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- pip
- (Optional) PostgreSQL for production

### Installation

```bash
# 1. Install Python dependencies
pip install -r requirements.txt --break-system-packages

# 2. Initialize database
python main.py --mode=setup

# 3. Run your first crawl
python main.py --mode=crawl

# 4. Process documents
python main.py --mode=process --limit=5
```

---

## 📊 Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    WEB CRAWLER                               │
│  (BAM, AMMC, ACAPS) → Download PDFs → Store Metadata        │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                  PREPROCESSING                               │
│  Extract Text → Detect Language → Clean & Normalize         │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│              RULE-BASED EXTRACTION (99%+ Precision)          │
│  Dates | Percentages | Amounts | Articles | Institutions    │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    AI LAYER                                  │
│  Classification → Impact Scoring → Summary Generation       │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                  VALIDATION ENGINE                           │
│  Confidence Check → Consistency → Flag for Review           │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    DASHBOARD                                 │
│  Filter | Search | Alert | Validate | Export                │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 Usage Examples

### 1. Full Pipeline Execution

```bash
# Run complete pipeline (all steps)
python main.py --mode=full --limit=10

# With PostgreSQL
python main.py --mode=full --db-type=postgresql --limit=10

# With AI features (requires API key)
python main.py --mode=full --api-key=YOUR_ANTHROPIC_API_KEY
```

### 2. Incremental Updates

```bash
# Check for new documents and process them
python main.py --mode=incremental
```

**Use case:** Daily cron job to monitor regulatory updates

```bash
# Add to crontab
0 9 * * * cd /path/to/project && python main.py --mode=incremental
```

### 3. Crawl Only

```bash
# Just fetch new documents (no processing)
python main.py --mode=crawl
```

### 4. Process Existing Documents

```bash
# Process documents already in database
python main.py --mode=process --limit=20
```

---

## 🎨 Dashboard Usage

### Launch Dashboard

```bash
# Install Streamlit first
pip install streamlit pandas --break-system-packages

# Run dashboard
streamlit run dashboard.py
```

### Dashboard Features

1. **Dashboard Tab**
   - Overview metrics
   - Recent documents
   - System health

2. **Documents Tab**
   - Filter by source, category, impact
   - Date range selection
   - Detailed document view

3. **Validation Queue**
   - Review flagged documents
   - Approve/reject
   - View confidence scores

4. **Analytics**
   - Document trends
   - Category distribution
   - Impact analysis

---

## 🔧 Configuration

### Database Configuration

**SQLite (Development)**
```python
# Default - no configuration needed
db = DatabaseManager(db_type='sqlite', db_path='regulatory_intel.db')
```

**PostgreSQL (Production)**
```python
db = DatabaseManager(
    db_type='postgresql',
    dbname='regulatory_intel',
    user='postgres',
    password='your_password',
    host='localhost',
    port=5432
)
```

### Crawler Configuration

Edit `src/crawler.py` to customize:

```python
# Add new sources
scrapers = {
    'BAM': BAMScraper(),
    'AMMC': AMMCScraper(),
    'ACAPS': ACAPSScraper(),
    'YOUR_SOURCE': YourScraper(),  # Add custom scraper
}
```

### Extraction Rules

Customize patterns in `src/extraction_rules.py`:

```python
# Example: Add new date format
pattern = r'your_custom_pattern'
```

---

## 📈 Performance Tuning

### Rule-Based Extraction (Target: 99%+ Precision)

**Current Confidence Scores:**
- Dates: 95-98%
- Percentages: 99%
- Monetary amounts: 92-95%
- Article references: 96-98%

**To improve:**
1. Add more patterns to extractors
2. Train on false positives
3. Add context validation

### AI Layer (Prevent Hallucination)

**Critical Safeguards:**
1. ✅ Force citation of exact sentences
2. ✅ 150-word limit on summaries
3. ✅ Validate against extracted entities
4. ✅ Confidence scoring

**Example AI Prompt:**
```
CRITICAL: Base summary ONLY on provided text.
Cite exact sentences.
Do not speculate or infer.
```

---

## 🔍 Monitoring & Validation

### Check System Health

```bash
# Get quality metrics
python -c "
from src.database import DatabaseManager
from src.validation import ValidationEngine

db = DatabaseManager(db_type='sqlite')
validator = ValidationEngine(db)

import json
metrics = validator.get_quality_metrics()
print(json.dumps(metrics, indent=2))
"
```

### Review Flagged Documents

```python
from src.validation import ValidationEngine

validator = ValidationEngine(db)
queue = validator.get_validation_queue(limit=10)

for item in queue:
    print(f"Document: {item['title']}")
    print(f"Reason: {item['flag_reason']}")
    print(f"Confidence: {item['rule_confidence']:.2%}")
```

---

## 🚨 Troubleshooting

### PDF Extraction Issues

**Problem:** No text extracted from PDF

**Solutions:**
1. Install additional dependencies:
   ```bash
   pip install pytesseract --break-system-packages
   ```
2. For scanned PDFs, add OCR:
   ```python
   # In preprocessing.py
   import pytesseract
   from PIL import Image
   ```

### Crawler Blocked

**Problem:** HTTP 403/429 errors

**Solutions:**
1. Increase delay between requests:
   ```python
   time.sleep(5)  # Increase from 2 to 5 seconds
   ```
2. Use rotating user agents
3. Add proxy support

### Database Performance

**Problem:** Slow queries

**Solutions:**
1. Add indexes:
   ```sql
   CREATE INDEX idx_custom ON table(column);
   ```
2. Use PostgreSQL for large datasets
3. Enable query caching

---

## 🎓 Advanced Features

### Amendment Detection

```python
# Add to your pipeline
from src.amendments import AmendmentDetector

detector = AmendmentDetector(db)
amendments = detector.detect_amendments(document_id)
```

### Deadline Tracker

```python
from datetime import datetime, timedelta

# Get upcoming deadlines
with db.get_connection() as conn:
    query = """
        SELECT * FROM compliance_obligations
        WHERE deadline_date BETWEEN ? AND ?
        AND status = 'active'
    """
    upcoming = conn.execute(
        query, 
        (datetime.now(), datetime.now() + timedelta(days=30))
    ).fetchall()
```

### Historical Comparison

```python
# Compare regulatory changes over time
from src.analytics import HistoricalAnalyzer

analyzer = HistoricalAnalyzer(db)
trend = analyzer.analyze_trend(
    category='Banking',
    metric='capital_ratios',
    period='2024-2025'
)
```

---

## 📚 API Reference

### DatabaseManager

```python
from src.database import DatabaseManager

db = DatabaseManager(db_type='sqlite', db_path='db.sqlite')

# Insert document
doc_id = db.insert_document({
    'title': 'Circular 123',
    'source': 'BAM',
    'url': 'https://...',
    'content_hash': 'abc123...',
})

# Check if document exists
exists = db.document_exists('abc123...')

# Get pending documents
pending = db.get_pending_documents(limit=10)
```

### RuleBasedExtractionEngine

```python
from src.extraction_rules import RuleBasedExtractionEngine

engine = RuleBasedExtractionEngine(db)

# Extract from text
entities = engine.extract_from_text("Circular text...")

# Process document
result = engine.process_document(document_id=1)

# Generate JSON summary
summary = engine.generate_json_summary(document_id=1)
```

### AILayer

```python
from src.ai_layer import AILayer

ai = AILayer(db, api_key='your_key')

# Process document
result = ai.process_document(document_id=1)

# Access components
classification = ai.classifier.classify_with_llm(text, title)
impact = ai.scorer.score_with_llm(text, entities)
summary = ai.summarizer.generate_with_llm(text, entities, classification, impact)
```

---

## 🤝 Contributing

### Adding a New Scraper

1. Create scraper class inheriting from `RegulatorySource`:

```python
class NewSourceScraper(RegulatorySource):
    def __init__(self):
        super().__init__(
            name="NewSource",
            base_url="https://newsource.ma",
            storage_path="data/pdfs/newsource"
        )
    
    def scrape(self) -> List[Dict]:
        # Implement scraping logic
        documents = []
        # ... scraping code ...
        return documents
```

2. Add to orchestrator:

```python
self.scrapers['NewSource'] = NewSourceScraper()
```

### Adding New Extraction Rules

```python
# In extraction_rules.py
class YourExtractor:
    @staticmethod
    def extract(text: str) -> List[ExtractedEntity]:
        entities = []
        # Add your patterns
        pattern = r'your_pattern'
        for match in re.finditer(pattern, text):
            # Extract and validate
            entities.append(ExtractedEntity(...))
        return entities
```

---

## 📄 License & Credits

**Morocco Regulatory Intelligence Platform**
Built for the Moroccan financial sector

**Technologies:**
- Python 3.10+
- SQLite / PostgreSQL
- BeautifulSoup4 (web scraping)
- PyPDF2 / pdfplumber (PDF processing)
- Anthropic Claude (AI analysis)
- Streamlit (dashboard)

**Regulatory Sources:**
- Bank Al-Maghrib (BAM)
- AMMC (Capital Markets Authority)
- ACAPS (Insurance Authority)

---

## 🆘 Support

For issues or questions:
1. Check the troubleshooting section
2. Review logs in `regulatory_intel.log`
3. Examine database state using the dashboard

**Debug Mode:**
```bash
# Run with verbose logging
python main.py --mode=full --limit=1 2>&1 | tee debug.log
```
