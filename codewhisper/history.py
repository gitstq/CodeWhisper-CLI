"""
会话历史管理模块
"""
import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict


@dataclass
class ChatMessage:
    """聊天消息"""
    role: str  # 'user' 或 'assistant'
    content: str
    timestamp: str
    model: str = ""


@dataclass
class ChatSession:
    """聊天会话"""
    id: str
    title: str
    messages: List[ChatMessage]
    created_at: str
    updated_at: str
    model_provider: str = ""
    model_name: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'title': self.title,
            'messages': [{'role': m.role, 'content': m.content, 
                         'timestamp': m.timestamp, 'model': m.model} 
                        for m in self.messages],
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'model_provider': self.model_provider,
            'model_name': self.model_name
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ChatSession':
        messages = [ChatMessage(**m) for m in data.get('messages', [])]
        return cls(
            id=data['id'],
            title=data['title'],
            messages=messages,
            created_at=data['created_at'],
            updated_at=data['updated_at'],
            model_provider=data.get('model_provider', ''),
            model_name=data.get('model_name', '')
        )


class HistoryManager:
    """历史记录管理器"""
    
    def __init__(self, history_dir: Path, max_history: int = 100):
        self.history_dir = Path(history_dir)
        self.history_dir.mkdir(parents=True, exist_ok=True)
        self.max_history = max_history
        self._sessions: Dict[str, ChatSession] = {}
        self._load_sessions()
    
    def _load_sessions(self):
        """加载所有会话"""
        if not self.history_dir.exists():
            return
        
        for file in self.history_dir.glob("*.json"):
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    session = ChatSession.from_dict(data)
                    self._sessions[session.id] = session
            except Exception as e:
                print(f"⚠️  加载会话失败 {file}: {e}")
    
    def _save_session(self, session: ChatSession):
        """保存会话"""
        filepath = self.history_dir / f"{session.id}.json"
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(session.to_dict(), f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"⚠️  保存会话失败: {e}")
    
    def _generate_id(self) -> str:
        """生成唯一ID"""
        now = datetime.now().isoformat()
        return hashlib.md5(now.encode()).hexdigest()[:12]
    
    def _cleanup_old_sessions(self):
        """清理旧会话"""
        if len(self._sessions) > self.max_history:
            sorted_sessions = sorted(
                self._sessions.values(),
                key=lambda x: x.updated_at
            )
            to_delete = sorted_sessions[:len(sorted_sessions) - self.max_history]
            for session in to_delete:
                self.delete(session.id)
    
    def create_session(self, title: str = "", model_provider: str = "", 
                      model_name: str = "") -> ChatSession:
        """创建新会话"""
        session_id = self._generate_id()
        now = datetime.now().isoformat()
        
        session = ChatSession(
            id=session_id,
            title=title or f"会话 {now[:19]}",
            messages=[],
            created_at=now,
            updated_at=now,
            model_provider=model_provider,
            model_name=model_name
        )
        
        self._sessions[session_id] = session
        self._save_session(session)
        self._cleanup_old_sessions()
        return session
    
    def get_session(self, session_id: str) -> Optional[ChatSession]:
        """获取会话"""
        return self._sessions.get(session_id)
    
    def add_message(self, session_id: str, role: str, content: str, 
                   model: str = "") -> Optional[ChatMessage]:
        """添加消息到会话"""
        session = self._sessions.get(session_id)
        if not session:
            return None
        
        message = ChatMessage(
            role=role,
            content=content,
            timestamp=datetime.now().isoformat(),
            model=model
        )
        
        session.messages.append(message)
        session.updated_at = datetime.now().isoformat()
        self._save_session(session)
        return message
    
    def delete(self, session_id: str) -> bool:
        """删除会话"""
        if session_id in self._sessions:
            del self._sessions[session_id]
            filepath = self.history_dir / f"{session_id}.json"
            if filepath.exists():
                filepath.unlink()
            return True
        return False
    
    def list_sessions(self, limit: int = None) -> List[ChatSession]:
        """列出所有会话"""
        sessions = sorted(
            self._sessions.values(),
            key=lambda x: x.updated_at,
            reverse=True
        )
        if limit:
            return sessions[:limit]
        return sessions
    
    def search(self, query: str) -> List[ChatSession]:
        """搜索会话"""
        query = query.lower()
        results = []
        
        for session in self._sessions.values():
            if query in session.title.lower():
                results.append(session)
                continue
            
            for msg in session.messages:
                if query in msg.content.lower():
                    results.append(session)
                    break
        
        return sorted(results, key=lambda x: x.updated_at, reverse=True)
    
    def clear_all(self):
        """清空所有历史"""
        for session_id in list(self._sessions.keys()):
            self.delete(session_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        total_sessions = len(self._sessions)
        total_messages = sum(len(s.messages) for s in self._sessions.values())
        
        return {
            "total_sessions": total_sessions,
            "total_messages": total_messages,
            "storage_dir": str(self.history_dir)
        }