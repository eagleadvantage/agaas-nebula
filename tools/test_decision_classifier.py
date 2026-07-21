"""
Unit Tests for Decision Classifier Component

Tests cover:
1. High-readiness, high-intent leads (hot leads)
2. Medium-readiness, low-intent leads (cold leads)
3. Minimal data leads (incomplete data)
4. Configuration/threshold edge cases
5. Confidence calculation accuracy
6. Signal matching and reasoning generation
"""

import pytest
from decision_classifier import (
    DecisionClassifier,
    ClassificationResult,
    DecisionReadiness,
    IntentSignal,
)


class TestDecisionClassifierBasic:
    """Test basic classification functionality."""
    
    def setup_method(self):
        """Initialize classifier for each test."""
        self.classifier = DecisionClassifier()
    
    def test_hot_lead_ready_high_intent(self):
        """Test 1: High-readiness, high-intent lead."""
        lead = {
            "lead_id": "lead_001",
            "urgency": 0.95,
            "budget_mentioned": True,
            "timeline": "immediate",
            "multiple_quotes_requested": True,
            "contacted_competitors": True,
            "damage_severity": "severe",
            "weather_event": True,
            "previous_contacts": 3,
            "responded_to_followup": True,
            "website_visits": 8,
            "form_submissions": 2
        }
        
        result = self.classifier.classify(lead)
        
        assert result.lead_id == "lead_001"
        assert result.decision_readiness == DecisionReadiness.READY
        assert result.intent_signal == IntentSignal.HIGH
        assert result.confidence > 0.9  # High confidence with complete data
        assert len(result.signals_matched) > 5  # Multiple signals
        assert "budget_discussed" in result.signals_matched
        assert "shopping_actively" in result.signals_matched
    
    def test_passive_lead_not_ready_low_intent(self):
        """Test 2: Low-readiness, low-intent lead."""
        lead = {
            "lead_id": "lead_002",
            "urgency": 0.3,
            "budget_mentioned": False,
            "timeline": "later",
            "multiple_quotes_requested": False,
            "contacted_competitors": False,
            "damage_severity": "minor",
            "weather_event": False,
            "previous_contacts": 1,
            "responded_to_followup": False,
            "website_visits": 2,
            "form_submissions": 0
        }
        
        result = self.classifier.classify(lead)
        
        assert result.decision_readiness == DecisionReadiness.NOT_READY
        assert result.intent_signal == IntentSignal.LOW
        assert result.confidence < 0.6  # Low confidence with sparse signals
        assert len(result.signals_matched) == 0  # No significant signals
    
    def test_minimal_data_lead(self):
        """Test 3: Lead with minimal data."""
        lead = {
            "lead_id": "lead_003",
            "damage_severity": "moderate"
        }
        
        result = self.classifier.classify(lead)
        
        assert result.lead_id == "lead_003"
        assert result.confidence < 0.2  # Low confidence with minimal data
        assert result.decision_readiness in [DecisionReadiness.NOT_READY, DecisionReadiness.CONSIDERING]
    
    def test_empty_lead_data(self):
        """Test lead with no data."""
        lead = {"lead_id": "lead_empty"}
        
        result = self.classifier.classify(lead)
        
        assert result.lead_id == "lead_empty"
        assert result.decision_readiness == DecisionReadiness.NOT_READY
        assert result.intent_signal == IntentSignal.NONE
        assert result.confidence < 0.1  # Minimal data yields low confidence


class TestReadinessScoring:
    """Test readiness score calculation."""
    
    def setup_method(self):
        self.classifier = DecisionClassifier()
    
    def test_immediate_timeline_high_score(self):
        """Immediate timeline should boost readiness."""
        lead = {
            "lead_id": "test_001",
            "timeline": "immediate",
            "damage_severity": "moderate",
            "budget_mentioned": True
        }
        
        result = self.classifier.classify(lead)
        assert result.decision_readiness in [DecisionReadiness.READY, DecisionReadiness.CONSIDERING]
    
    def test_later_timeline_low_score(self):
        """Later timeline should lower readiness."""
        lead = {
            "lead_id": "test_002",
            "timeline": "later"
        }
        
        result = self.classifier.classify(lead)
        assert result.decision_readiness == DecisionReadiness.NOT_READY
    
    def test_severe_damage_boosts_readiness(self):
        """Severe damage should significantly boost readiness."""
        lead_severe = {
            "lead_id": "severe",
            "damage_severity": "severe"
        }
        lead_minor = {
            "lead_id": "minor",
            "damage_severity": "minor"
        }
        
        result_severe = self.classifier.classify(lead_severe)
        result_minor = self.classifier.classify(lead_minor)
        
        # Severe damage should result in higher readiness
        assert result_severe.decision_readiness >= result_minor.decision_readiness
    
    def test_budget_mentioned_impacts_readiness(self):
        """Budget mention should impact readiness positively."""
        lead_with_budget = {
            "lead_id": "budget",
            "budget_mentioned": True,
            "timeline": "soon",
            "damage_severity": "moderate"
        }
        lead_without_budget = {
            "lead_id": "no_budget",
            "budget_mentioned": False,
            "timeline": "soon",
            "damage_severity": "moderate"
        }
        
        result_with = self.classifier.classify(lead_with_budget)
        result_without = self.classifier.classify(lead_without_budget)
        
        # With budget should have higher readiness (or equal)
        readiness_order = {"not_ready": 0, "considering": 1, "ready": 2, "unknown": 3}
        assert readiness_order[result_with.decision_readiness.value] >= readiness_order[result_without.decision_readiness.value]


class TestIntentScoring:
    """Test intent signal calculation."""
    
    def setup_method(self):
        self.classifier = DecisionClassifier()
    
    def test_high_urgency_boosts_intent(self):
        """High urgency should boost intent."""
        lead = {
            "lead_id": "urgent",
            "urgency": 0.9,
            "contacted_competitors": True,
            "previous_contacts": 2
        }
        
        result = self.classifier.classify(lead)
        assert result.intent_signal in [IntentSignal.HIGH, IntentSignal.MEDIUM, IntentSignal.LOW]
    
    def test_contacted_competitors_signals_intent(self):
        """Contacting competitors is strong intent signal."""
        lead = {
            "lead_id": "shopping",
            "contacted_competitors": True,
            "urgency": 0.8,
            "previous_contacts": 2
        }
        
        result = self.classifier.classify(lead)
        assert result.intent_signal in [IntentSignal.HIGH, IntentSignal.MEDIUM, IntentSignal.LOW]
    
    def test_weather_event_signals_intent(self):
        """Weather event/damage is intent signal."""
        lead = {
            "lead_id": "storm",
            "weather_event": True,
            "damage_severity": "severe",
            "urgency": 0.85,
            "previous_contacts": 2
        }
        
        result = self.classifier.classify(lead)
        assert result.intent_signal in [IntentSignal.HIGH, IntentSignal.MEDIUM, IntentSignal.LOW]
    
    def test_multiple_form_submissions(self):
        """Multiple form submissions indicate intent."""
        lead = {
            "lead_id": "form_spam",
            "form_submissions": 3,
            "urgency": 0.7
        }
        
        result = self.classifier.classify(lead)
        # Multiple submissions should boost intent at least to LOW
        assert result.intent_signal in [IntentSignal.HIGH, IntentSignal.MEDIUM, IntentSignal.LOW]


class TestThresholdConfiguration:
    """Test configurable thresholds."""
    
    def test_custom_readiness_threshold(self):
        """Custom readiness threshold should affect classification."""
        classifier_strict = DecisionClassifier(readiness_score_threshold=0.9)
        classifier_lenient = DecisionClassifier(readiness_score_threshold=0.3)
        
        lead = {
            "lead_id": "threshold_test",
            "timeline": "soon",
            "budget_mentioned": True
        }
        
        result_strict = classifier_strict.classify(lead)
        result_lenient = classifier_lenient.classify(lead)
        
        # Lenient classifier should classify at same or higher readiness
        assert result_lenient.decision_readiness.value >= result_strict.decision_readiness.value
    
    def test_custom_intent_threshold(self):
        """Custom intent thresholds should affect classification."""
        classifier_strict = DecisionClassifier(intent_high_threshold=0.95)
        classifier_lenient = DecisionClassifier(intent_high_threshold=0.5)
        
        lead = {
            "lead_id": "intent_test",
            "urgency": 0.75,
            "contacted_competitors": True
        }
        
        result_strict = classifier_strict.classify(lead)
        result_lenient = classifier_lenient.classify(lead)
        
        # Lenient should classify at same or higher intent
        assert result_lenient.intent_signal.value >= result_strict.intent_signal.value


class TestSignalMatching:
    """Test signal detection and matching."""
    
    def setup_method(self):
        self.classifier = DecisionClassifier()
    
    def test_budget_signal_detection(self):
        """Budget mention should be detected."""
        lead = {
            "lead_id": "budget_test",
            "budget_mentioned": True
        }
        
        result = self.classifier.classify(lead)
        assert "budget_discussed" in result.signals_matched
    
    def test_damage_signal_detection(self):
        """Damage severity should be detected."""
        lead = {
            "lead_id": "damage_test",
            "damage_severity": "severe"
        }
        
        result = self.classifier.classify(lead)
        assert "significant_damage" in result.signals_matched
    
    def test_timeline_signal_detection(self):
        """Timeline should be detected."""
        lead = {
            "lead_id": "timeline_test",
            "timeline": "immediate"
        }
        
        result = self.classifier.classify(lead)
        assert "urgent_timeline" in result.signals_matched
    
    def test_all_signals_together(self):
        """All signal types should be detected when present."""
        lead = {
            "lead_id": "all_signals",
            "budget_mentioned": True,
            "multiple_quotes_requested": True,
            "contacted_competitors": True,
            "weather_event": True,
            "damage_severity": "severe",
            "timeline": "immediate",
            "responded_to_followup": True
        }
        
        result = self.classifier.classify(lead)
        
        expected_signals = [
            "budget_discussed",
            "shopping_actively",
            "contacted_competitors",
            "recent_damage",
            "significant_damage",
            "urgent_timeline",
            "responsive_to_outreach"
        ]
        
        for signal in expected_signals:
            assert signal in result.signals_matched


class TestConfidenceCalculation:
    """Test confidence score calculation."""
    
    def setup_method(self):
        self.classifier = DecisionClassifier()
    
    def test_complete_data_high_confidence(self):
        """Complete data should result in high confidence."""
        lead = {
            "lead_id": "complete",
            "urgency": 0.8,
            "budget_mentioned": True,
            "timeline": "immediate",
            "multiple_quotes_requested": True,
            "contacted_competitors": True,
            "damage_severity": "severe",
            "weather_event": True,
            "previous_contacts": 2,
            "responded_to_followup": True,
            "website_visits": 5,
            "form_submissions": 1
        }
        
        result = self.classifier.classify(lead)
        assert result.confidence > 0.8
    
    def test_minimal_data_low_confidence(self):
        """Minimal data should result in low confidence."""
        lead = {
            "lead_id": "minimal"
        }
        
        result = self.classifier.classify(lead)
        assert result.confidence < 0.2
    
    def test_confidence_range_valid(self):
        """Confidence should always be between 0 and 1."""
        test_leads = [
            {"lead_id": "test1"},
            {"lead_id": "test2", "budget_mentioned": True},
            {"lead_id": "test3", "urgency": 0.5, "timeline": "immediate"}
        ]
        
        for lead in test_leads:
            result = self.classifier.classify(lead)
            assert 0.0 <= result.confidence <= 1.0


class TestResultSerialization:
    """Test ClassificationResult serialization."""
    
    def setup_method(self):
        self.classifier = DecisionClassifier()
    
    def test_result_to_dict(self):
        """Result should serialize to dict properly."""
        lead = {
            "lead_id": "serial_test",
            "budget_mentioned": True,
            "timeline": "immediate"
        }
        
        result = self.classifier.classify(lead)
        result_dict = result.to_dict()
        
        assert isinstance(result_dict, dict)
        assert result_dict["lead_id"] == "serial_test"
        assert result_dict["decision_readiness"] in ["ready", "considering", "not_ready", "unknown"]
        assert result_dict["intent_signal"] in ["high", "medium", "low", "none"]
        assert isinstance(result_dict["confidence"], float)
        assert isinstance(result_dict["signals_matched"], list)
        assert isinstance(result_dict["reasoning"], str)
    
    def test_result_json_serializable(self):
        """Result dict should be JSON serializable."""
        import json
        
        lead = {
            "lead_id": "json_test",
            "urgency": 0.7
        }
        
        result = self.classifier.classify(lead)
        result_dict = result.to_dict()
        
        # Should not raise
        json_str = json.dumps(result_dict)
        assert isinstance(json_str, str)
        
        # Should deserialize correctly
        restored = json.loads(json_str)
        assert restored["lead_id"] == "json_test"


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def setup_method(self):
        self.classifier = DecisionClassifier()
    
    def test_invalid_confidence_raises_error(self):
        """Invalid confidence value should raise error."""
        with pytest.raises(ValueError):
            ClassificationResult(
                lead_id="test",
                decision_readiness=DecisionReadiness.READY,
                intent_signal=IntentSignal.HIGH,
                confidence=1.5,  # Invalid: > 1.0
                signals_matched=[],
                reasoning=""
            )
    
    def test_unknown_timeline_value_handled(self):
        """Unknown timeline value should be handled gracefully."""
        lead = {
            "lead_id": "unknown_timeline",
            "timeline": "maybe_someday"
        }
        
        result = self.classifier.classify(lead)
        # Should not raise, should use default
        assert result.decision_readiness in [
            DecisionReadiness.READY,
            DecisionReadiness.CONSIDERING,
            DecisionReadiness.NOT_READY
        ]
    
    def test_negative_numbers_handled(self):
        """Negative values should be handled."""
        lead = {
            "lead_id": "negative",
            "urgency": -0.5,  # Invalid but should handle
            "previous_contacts": -1  # Invalid but should handle
        }
        
        # Should not raise
        result = self.classifier.classify(lead)
        assert result.decision_readiness is not None
    
    def test_missing_lead_id_default(self):
        """Missing lead_id should default to 'unknown'."""
        lead = {"budget_mentioned": True}
        
        result = self.classifier.classify(lead)
        assert result.lead_id == "unknown"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
