"""
Memory systems for context retention and learning.
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass
class MemoryEntry:
    """A single memory entry."""
    
    id: str
    content: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    importance: float = 0.5  # 0-1 scale
    access_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "importance": self.importance,
            "access_count": self.access_count,
            "metadata": self.metadata
        }


class ShortTermMemory:
    """Working memory for current evaluation session."""
    
    def __init__(self, capacity: int = 100):
        """
        Initialize short-term memory.
        
        Args:
            capacity: Maximum number of entries to retain
        """
        self.capacity = capacity
        self._memories: List[MemoryEntry] = []
    
    def add(
        self,
        id: str,
        content: Dict[str, Any],
        importance: float = 0.5,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Add a memory entry.
        
        Args:
            id: Unique identifier
            content: Memory content
            importance: Importance score (0-1)
            metadata: Additional metadata
        """
        entry = MemoryEntry(
            id=id,
            content=content,
            importance=importance,
            metadata=metadata or {}
        )
        
        self._memories.append(entry)
        
        # Evict least important if over capacity
        if len(self._memories) > self.capacity:
            self._memories.sort(key=lambda x: (x.importance, x.access_count))
            self._memories = self._memories[1:]  # Remove least important
    
    def get(self, id: str) -> Optional[MemoryEntry]:
        """
        Retrieve a memory by ID.
        
        Args:
            id: Memory ID
            
        Returns:
            Memory entry or None
        """
        for memory in self._memories:
            if memory.id == id:
                memory.access_count += 1
                return memory
        return None
    
    def search(
        self,
        query: Dict[str, Any],
        limit: int = 10
    ) -> List[MemoryEntry]:
        """
        Search memories by content.
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            List of matching memories
        """
        results = []
        
        for memory in self._memories:
            # Simple matching - check if query keys exist in content
            match = all(
                memory.content.get(k) == v
                for k, v in query.items()
            )
            if match:
                memory.access_count += 1
                results.append(memory)
        
        # Sort by importance and access count
        results.sort(key=lambda x: (x.importance, x.access_count), reverse=True)
        return results[:limit]
    
    def get_recent(self, limit: int = 10) -> List[MemoryEntry]:
        """
        Get most recent memories.
        
        Args:
            limit: Maximum results
            
        Returns:
            List of recent memories
        """
        sorted_memories = sorted(
            self._memories,
            key=lambda x: x.timestamp,
            reverse=True
        )
        return sorted_memories[:limit]
    
    def clear(self):
        """Clear all memories."""
        self._memories.clear()
    
    def size(self) -> int:
        """Get number of memories."""
        return len(self._memories)


class LongTermMemory:
    """Persistent storage of evaluation patterns and learnings."""
    
    def __init__(self, storage_path: Optional[str] = None):
        """
        Initialize long-term memory.
        
        Args:
            storage_path: Path to persistent storage file
        """
        self.storage_path = storage_path
        self._knowledge_base: Dict[str, Any] = {
            "patterns": [],
            "best_practices": [],
            "common_issues": [],
            "successful_recommendations": []
        }
        
        if storage_path:
            self._load()
    
    def add_pattern(self, pattern: Dict[str, Any]):
        """
        Add a learned pattern.
        
        Args:
            pattern: Pattern to store
        """
        self._knowledge_base["patterns"].append({
            **pattern,
            "timestamp": datetime.now().isoformat()
        })
        self._save()
    
    def add_best_practice(self, practice: Dict[str, Any]):
        """
        Add a best practice.
        
        Args:
            practice: Best practice to store
        """
        self._knowledge_base["best_practices"].append({
            **practice,
            "timestamp": datetime.now().isoformat()
        })
        self._save()
    
    def add_common_issue(self, issue: Dict[str, Any]):
        """
        Add a common issue.
        
        Args:
            issue: Issue to store
        """
        self._knowledge_base["common_issues"].append({
            **issue,
            "timestamp": datetime.now().isoformat()
        })
        self._save()
    
    def record_recommendation_outcome(
        self,
        recommendation: str,
        outcome: str,
        effectiveness: float
    ):
        """
        Record the outcome of a recommendation.
        
        Args:
            recommendation: The recommendation text
            outcome: Outcome description
            effectiveness: Effectiveness score (0-1)
        """
        self._knowledge_base["successful_recommendations"].append({
            "recommendation": recommendation,
            "outcome": outcome,
            "effectiveness": effectiveness,
            "timestamp": datetime.now().isoformat()
        })
        self._save()
    
    def get_patterns(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get learned patterns.
        
        Args:
            category: Optional category filter
            
        Returns:
            List of patterns
        """
        patterns = self._knowledge_base.get("patterns", [])
        if category:
            return [p for p in patterns if p.get("category") == category]
        return patterns
    
    def get_best_practices(self) -> List[Dict[str, Any]]:
        """Get best practices."""
        return self._knowledge_base.get("best_practices", [])
    
    def get_common_issues(self) -> List[Dict[str, Any]]:
        """Get common issues."""
        return self._knowledge_base.get("common_issues", [])
    
    def get_top_recommendations(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get most effective recommendations.
        
        Args:
            limit: Maximum results
            
        Returns:
            List of top recommendations
        """
        recommendations = self._knowledge_base.get("successful_recommendations", [])
        sorted_recs = sorted(
            recommendations,
            key=lambda x: x.get("effectiveness", 0),
            reverse=True
        )
        return sorted_recs[:limit]
    
    def _save(self):
        """Save to persistent storage."""
        if self.storage_path:
            try:
                with open(self.storage_path, 'w') as f:
                    json.dump(self._knowledge_base, f, indent=2)
            except Exception as e:
                print(f"Warning: Failed to save long-term memory: {e}")
    
    def _load(self):
        """Load from persistent storage."""
        if self.storage_path:
            try:
                with open(self.storage_path, 'r') as f:
                    self._knowledge_base = json.load(f)
            except FileNotFoundError:
                pass  # File doesn't exist yet
            except Exception as e:
                print(f"Warning: Failed to load long-term memory: {e}")
