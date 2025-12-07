from typing import Dict, Set, Tuple, Optional
from functools import lru_cache
import logging
from templates.structure import DOCUMENT_STRUCTURE

logger = logging.getLogger("validation")

class ValidationCache:
    """
    Provides O(1) validation lookups for sections and subsections instead of expensive O(n) loops.
    Caches the validation structure for fast access.
    """
    
    def __init__(self):
        self._section_cache: Dict[str, Set[str]] = {}
        self._subsection_cache: Dict[str, Dict[str, Set[str]]] = {}
        self._initialized_topics: Set[str] = set()
    
    def _initialize_topic(self, topic: str) -> None:
        """Initialize the cache for a specific topic."""
        if topic in self._initialized_topics:
            return
            
        if topic not in DOCUMENT_STRUCTURE:
            logger.warning(f"Topic '{topic}' not found in DOCUMENT_STRUCTURE")
            return
        
        sections = set()
        subsections = {}
        
        for sec_obj in DOCUMENT_STRUCTURE[topic]:
            section_name = list(sec_obj.keys())[0]
            section_subsections = set(sec_obj[section_name])
            
            sections.add(section_name)
            subsections[section_name] = section_subsections
        
        self._section_cache[topic] = sections
        self._subsection_cache[topic] = subsections
        self._initialized_topics.add(topic)
        
        logger.debug(f"Initialized validation cache for topic '{topic}': {len(sections)} sections")
    
    def is_valid_section(self, topic: str, section: str) -> bool:
        """Check if a section is valid for the given topic. O(1) operation."""
        self._initialize_topic(topic)
        return section in self._section_cache.get(topic, set())
    
    def is_valid_subsection(self, topic: str, section: str, subsection: str) -> bool:
        """Check if a subsection is valid for the given topic and section. O(1) operation."""
        self._initialize_topic(topic)
        topic_subsections = self._subsection_cache.get(topic, {})
        section_subsections = topic_subsections.get(section, set())
        return subsection in section_subsections
    
    def validate_section_subsection(self, topic: str, section: str, subsection: str) -> Tuple[bool, bool]:
        """
        Validate both section and subsection. Returns (section_valid, subsection_valid).
        More efficient than calling is_valid_section and is_valid_subsection separately.
        """
        self._initialize_topic(topic)
        
        if topic not in self._section_cache:
            return False, False
        
        section_valid = section in self._section_cache[topic]
        if not section_valid:
            return False, False
        
        topic_subsections = self._subsection_cache.get(topic, {})
        section_subsections = topic_subsections.get(section, set())
        subsection_valid = subsection in section_subsections
        
        return section_valid, subsection_valid
    
    def get_sections(self, topic: str) -> Set[str]:
        """Get all valid sections for a topic."""
        self._initialize_topic(topic)
        return self._section_cache.get(topic, set()).copy()
    
    def get_subsections(self, topic: str, section: str) -> Set[str]:
        """Get all valid subsections for a topic and section."""
        self._initialize_topic(topic)
        topic_subsections = self._subsection_cache.get(topic, {})
        return topic_subsections.get(section, set()).copy()

# Global validation cache instance
_validation_cache = ValidationCache()

def validate_section_subsection(topic: str, section: str, subsection: str) -> Tuple[bool, str]:
    """
    Optimized validation function with O(1) lookups.
    Returns (is_valid, error_message).
    """
    if topic not in DOCUMENT_STRUCTURE:
        return False, f"Unknown topic '{topic}'"
    
    section_valid, subsection_valid = _validation_cache.validate_section_subsection(topic, section, subsection)
    
    if not section_valid:
        return False, f"Invalid section '{section}' for topic '{topic}'"
    
    if not subsection_valid:
        return False, f"Invalid subsection '{subsection}' for section '{section}'"
    
    return True, ""

@lru_cache(maxsize=1000)
def is_valid_section_cached(topic: str, section: str) -> bool:
    """Cached validation for sections with LRU eviction."""
    return _validation_cache.is_valid_section(topic, section)

@lru_cache(maxsize=2000)
def is_valid_subsection_cached(topic: str, section: str, subsection: str) -> bool:
    """Cached validation for subsections with LRU eviction."""
    return _validation_cache.is_valid_subsection(topic, section, subsection)

def get_validation_cache() -> ValidationCache:
    """Get the global validation cache instance."""
    return _validation_cache

def clear_validation_cache() -> None:
    """Clear the validation cache (useful for testing or structure updates)."""
    global _validation_cache
    _validation_cache = ValidationCache()
    is_valid_section_cached.cache_clear()
    is_valid_subsection_cached.cache_clear() 