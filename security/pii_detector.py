
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

# Initialize Presidio engines
analyzer = AnalyzerEngine()
anonymizer = AnonymizerEngine()


def anonymize_pii(text: str) -> str:

    # Step 1: Detect PII
    results = analyzer.analyze(
        text=text,
        language="en"
    )

    # Step 2: Mask detected PII
    
    anonymized_result = anonymizer.anonymize(
    text=text,
    analyzer_results=results,
    operators={
        "PERSON": OperatorConfig("keep", {})
        }
    )
    return anonymized_result.text