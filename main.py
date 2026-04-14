#!/usr/bin/env python3
"""
Morocco Regulatory Intelligence Platform - Main Orchestrator

Runs the complete pipeline:
1. Crawl regulatory sources
2. Extract text from PDFs
3. Run rule-based extraction
4. Apply AI analysis
5. Validate results
"""
import sys
import logging
from pathlib import Path
from typing import List, Dict
import argparse
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from database import DatabaseManager
from crawler import CrawlerOrchestrator
from preprocessing import PreprocessingPipeline
from extraction_rules import RuleBasedExtractionEngine
from ai_layer import AILayer
from validation import ValidationEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('regulatory_intel.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class PipelineOrchestrator:
    """Orchestrates the complete regulatory intelligence pipeline"""
    
    def __init__(self, db_type: str = 'sqlite', **db_config):
        """
        Initialize pipeline
        
        Args:
            db_type: 'sqlite' or 'postgresql'
            **db_config: Database configuration parameters
        """
        logger.info("Initializing Morocco Regulatory Intelligence Platform...")
        
        # Initialize database
        self.db = DatabaseManager(db_type=db_type, **db_config)
        
        # Initialize components
        self.crawler = CrawlerOrchestrator(self.db)
        self.preprocessor = PreprocessingPipeline(self.db)
        self.extractor = RuleBasedExtractionEngine(self.db)
        self.ai = AILayer(self.db, api_key=db_config.get('api_key'))
        self.validator = ValidationEngine(self.db)
        
        logger.info("✓ Pipeline initialized")
    
    def setup_database(self):
        """Initialize database schema"""
        logger.info("Setting up database schema...")
        try:
            self.db.initialize_schema()
            logger.info("✓ Database schema initialized")
        except Exception as e:
            logger.warning(f"Schema initialization warning (may already exist): {e}")
    
    def run_full_pipeline(self, 
                         crawl: bool = True,
                         preprocess: bool = True,
                         extract: bool = True,
                         analyze: bool = True,
                         validate: bool = True,
                         limit: int = None) -> Dict:
        """
        Run the complete pipeline
        
        Args:
            crawl: Run web crawler
            preprocess: Run preprocessing
            extract: Run rule-based extraction
            analyze: Run AI analysis
            validate: Run validation
            limit: Limit number of documents to process
        
        Returns:
            Pipeline execution statistics
        """
        stats = {
            'start_time': datetime.now(),
            'crawl': {},
            'preprocess': {},
            'extract': {},
            'ai': {},
            'validation': {}
        }
        
        logger.info("\n" + "="*80)
        logger.info("MOROCCO REGULATORY INTELLIGENCE PIPELINE - FULL RUN")
        logger.info("="*80 + "\n")
        
        # Step 1: Crawl
        if crawl:
            logger.info("\n[STEP 1/5] CRAWLING REGULATORY SOURCES\n")
            stats['crawl'] = self.crawler.run_crawl(download_pdfs=True)
        
        # Step 2: Preprocess
        if preprocess:
            logger.info("\n[STEP 2/5] PREPROCESSING DOCUMENTS\n")
            batch_limit = limit or 10
            stats['preprocess'] = self.preprocessor.process_batch(limit=batch_limit)
        
        # Step 3: Rule-based Extraction
        if extract:
            logger.info("\n[STEP 3/5] EXTRACTING ENTITIES (RULE-BASED)\n")
            
            # Get documents ready for extraction
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                query = """
                    SELECT id 
                    FROM regulatory_documents 
                    WHERE status = 'extracted' 
                    LIMIT ?
                """ if self.db.db_type == 'sqlite' else """
                    SELECT id 
                    FROM regulatory_documents 
                    WHERE status = 'extracted' 
                    LIMIT %s
                """
                cursor.execute(query, (limit or 10,))
                docs = cursor.fetchall()
            
            extracted_count = 0
            for doc in docs:
                doc_id = doc[0] if self.db.db_type == 'sqlite' else doc['id']
                result = self.extractor.process_document(doc_id)
                if result['status'] == 'success':
                    extracted_count += 1
            
            stats['extract']['documents_processed'] = extracted_count
        
        # Step 4: AI Analysis
        if analyze:
            logger.info("\n[STEP 4/5] AI ANALYSIS\n")
            
            # Get documents ready for AI
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                query = """
                    SELECT id 
                    FROM regulatory_documents 
                    WHERE status = 'entities_extracted' 
                    LIMIT ?
                """ if self.db.db_type == 'sqlite' else """
                    SELECT id 
                    FROM regulatory_documents 
                    WHERE status = 'entities_extracted' 
                    LIMIT %s
                """
                cursor.execute(query, (limit or 5,))
                docs = cursor.fetchall()
            
            analyzed_count = 0
            for doc in docs:
                doc_id = doc[0] if self.db.db_type == 'sqlite' else doc['id']
                result = self.ai.process_document(doc_id)
                if result['status'] == 'success':
                    analyzed_count += 1
            
            stats['ai']['documents_processed'] = analyzed_count
        
        # Step 5: Validation
        if validate:
            logger.info("\n[STEP 5/5] VALIDATION\n")
            
            # Get documents ready for validation
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                query = """
                    SELECT id 
                    FROM regulatory_documents 
                    WHERE status = 'ai_processed' 
                    LIMIT ?
                """ if self.db.db_type == 'sqlite' else """
                    SELECT id 
                    FROM regulatory_documents 
                    WHERE status = 'ai_processed' 
                    LIMIT %s
                """
                cursor.execute(query, (limit or 10,))
                docs = cursor.fetchall()
            
            validated_count = 0
            flagged_count = 0
            
            for doc in docs:
                doc_id = doc[0] if self.db.db_type == 'sqlite' else doc['id']
                result = self.validator.validate_document(doc_id)
                if result['status'] == 'approved':
                    validated_count += 1
                else:
                    flagged_count += 1
            
            stats['validation']['validated'] = validated_count
            stats['validation']['flagged'] = flagged_count
        
        stats['end_time'] = datetime.now()
        stats['duration'] = (stats['end_time'] - stats['start_time']).total_seconds()
        
        # Print summary
        self._print_summary(stats)
        
        return stats
    
    def _print_summary(self, stats: Dict):
        """Print pipeline execution summary"""
        logger.info("\n" + "="*80)
        logger.info("PIPELINE EXECUTION SUMMARY")
        logger.info("="*80)
        
        logger.info(f"\nExecution Time: {stats['duration']:.2f} seconds")
        
        if stats.get('crawl'):
            logger.info("\nCrawling:")
            logger.info(f"  New documents: {stats['crawl'].get('new_documents', 0)}")
            logger.info(f"  Duplicates: {stats['crawl'].get('duplicates', 0)}")
        
        if stats.get('preprocess'):
            logger.info("\nPreprocessing:")
            logger.info(f"  Processed: {stats['preprocess'].get('processed', 0)}")
            logger.info(f"  Succeeded: {stats['preprocess'].get('succeeded', 0)}")
        
        if stats.get('extract'):
            logger.info("\nExtraction:")
            logger.info(f"  Documents: {stats['extract'].get('documents_processed', 0)}")
        
        if stats.get('ai'):
            logger.info("\nAI Analysis:")
            logger.info(f"  Documents: {stats['ai'].get('documents_processed', 0)}")
        
        if stats.get('validation'):
            logger.info("\nValidation:")
            logger.info(f"  Validated: {stats['validation'].get('validated', 0)}")
            logger.info(f"  Flagged for review: {stats['validation'].get('flagged', 0)}")
        
        # Overall system metrics
        metrics = self.validator.get_quality_metrics()
        logger.info("\nSystem Quality Metrics:")
        logger.info(f"  Total documents: {metrics['total_documents']}")
        logger.info(f"  Avg rule confidence: {metrics['avg_rule_confidence']:.2%}")
        logger.info(f"  Avg AI confidence: {metrics['avg_ai_confidence']:.2%}")
        logger.info(f"  Approval rate: {metrics['approval_rate']:.1f}%")
        logger.info(f"  Pending reviews: {metrics['pending_reviews']}")
        
        logger.info("\n" + "="*80 + "\n")
    
    def run_incremental_update(self):
        """Run incremental update (crawler only for new documents)"""
        logger.info("Running incremental update...")
        
        # Only crawl for new documents
        stats = self.crawler.run_crawl(download_pdfs=True)
        
        if stats['new_documents'] > 0:
            logger.info(f"Found {stats['new_documents']} new documents. Running processing...")
            
            # Process only the new documents
            self.run_full_pipeline(
                crawl=False,
                preprocess=True,
                extract=True,
                analyze=True,
                validate=True,
                limit=stats['new_documents']
            )
        else:
            logger.info("No new documents found.")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Morocco Regulatory Intelligence Platform'
    )
    
    parser.add_argument(
        '--mode',
        choices=['setup', 'full', 'incremental', 'crawl', 'process'],
        default='full',
        help='Execution mode'
    )
    
    parser.add_argument(
        '--db-type',
        choices=['sqlite', 'postgresql'],
        default='sqlite',
        help='Database type'
    )
    
    parser.add_argument(
        '--db-path',
        default='regulatory_intel.db',
        help='SQLite database path'
    )
    
    parser.add_argument(
        '--limit',
        type=int,
        help='Limit number of documents to process'
    )
    
    parser.add_argument(
        '--api-key',
        help='Anthropic API key for AI features'
    )
    
    args = parser.parse_args()
    
    # Initialize pipeline
    pipeline = PipelineOrchestrator(
        db_type=args.db_type,
        db_path=args.db_path,
        api_key=args.api_key
    )
    
    # Execute based on mode
    if args.mode == 'setup':
        pipeline.setup_database()
        logger.info("Setup complete. Run with --mode=full to start processing.")
    
    elif args.mode == 'full':
        pipeline.setup_database()
        pipeline.run_full_pipeline(limit=args.limit)
    
    elif args.mode == 'incremental':
        pipeline.run_incremental_update()
    
    elif args.mode == 'crawl':
        pipeline.setup_database()
        stats = pipeline.crawler.run_crawl(download_pdfs=True)
        logger.info(f"Crawl complete: {stats['new_documents']} new documents")
    
    elif args.mode == 'process':
        pipeline.run_full_pipeline(
            crawl=False,
            limit=args.limit
        )


if __name__ == "__main__":
    main()
