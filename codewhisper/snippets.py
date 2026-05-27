"""
代码片段管理模块
"""
import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict


@dataclass
class CodeSnippet:
    """代码片段数据类"""
    id: str
    title: str
    code: str
    language: str
    description: str
    tags: List[str]
    created_at: str
    updated_at: str
    source: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CodeSnippet':
        return cls(**data)


class SnippetManager:
    """代码片段管理器"""
    
    def __init__(self, storage_dir: Path):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.snippets_file = self.storage_dir / "snippets.json"
        self._snippets: Dict[str, CodeSnippet] = {}
        self._load_snippets()
    
    def _load_snippets(self):
        """加载代码片段"""
        if self.snippets_file.exists():
            try:
                with open(self.snippets_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for item in data:
                        snippet = CodeSnippet.from_dict(item)
                        self._snippets[snippet.id] = snippet
            except Exception as e:
                print(f"⚠️  加载代码片段失败: {e}")
    
    def _save_snippets(self):
        """保存代码片段"""
        try:
            data = [s.to_dict() for s in self._snippets.values()]
            with open(self.snippets_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"⚠️  保存代码片段失败: {e}")
    
    def _generate_id(self, code: str) -> str:
        """生成唯一ID"""
        hash_obj = hashlib.md5(code.encode())
        return hash_obj.hexdigest()[:12]
    
    def add(self, title: str, code: str, language: str = "text", 
            description: str = "", tags: List[str] = None, source: str = "") -> CodeSnippet:
        """添加代码片段"""
        snippet_id = self._generate_id(code)
        now = datetime.now().isoformat()
        
        snippet = CodeSnippet(
            id=snippet_id,
            title=title,
            code=code,
            language=language,
            description=description,
            tags=tags or [],
            created_at=now,
            updated_at=now,
            source=source
        )
        
        self._snippets[snippet_id] = snippet
        self._save_snippets()
        return snippet
    
    def get(self, snippet_id: str) -> Optional[CodeSnippet]:
        """获取代码片段"""
        return self._snippets.get(snippet_id)
    
    def delete(self, snippet_id: str) -> bool:
        """删除代码片段"""
        if snippet_id in self._snippets:
            del self._snippets[snippet_id]
            self._save_snippets()
            return True
        return False
    
    def update(self, snippet_id: str, **kwargs) -> Optional[CodeSnippet]:
        """更新代码片段"""
        snippet = self._snippets.get(snippet_id)
        if snippet:
            for key, value in kwargs.items():
                if hasattr(snippet, key):
                    setattr(snippet, key, value)
            snippet.updated_at = datetime.now().isoformat()
            self._save_snippets()
        return snippet
    
    def list_all(self) -> List[CodeSnippet]:
        """列出所有代码片段"""
        return sorted(self._snippets.values(), 
                     key=lambda x: x.updated_at, reverse=True)
    
    def search(self, query: str = "", tags: List[str] = None, 
               language: str = "") -> List[CodeSnippet]:
        """搜索代码片段"""
        results = []
        query = query.lower()
        
        for snippet in self._snippets.values():
            # 标签过滤
            if tags and not any(tag in snippet.tags for tag in tags):
                continue
            
            # 语言过滤
            if language and snippet.language.lower() != language.lower():
                continue
            
            # 关键词搜索
            if query:
                if (query in snippet.title.lower() or 
                    query in snippet.description.lower() or
                    query in snippet.code.lower() or
                    any(query in tag.lower() for tag in snippet.tags)):
                    results.append(snippet)
            else:
                results.append(snippet)
        
        return sorted(results, key=lambda x: x.updated_at, reverse=True)
    
    def get_by_language(self, language: str) -> List[CodeSnippet]:
        """按语言获取代码片段"""
        return [s for s in self._snippets.values() 
                if s.language.lower() == language.lower()]
    
    def get_tags(self) -> List[str]:
        """获取所有标签"""
        tags = set()
        for snippet in self._snippets.values():
            tags.update(snippet.tags)
        return sorted(list(tags))
    
    def get_languages(self) -> List[str]:
        """获取所有语言"""
        languages = set(s.language for s in self._snippets.values())
        return sorted(list(languages))
    
    def export(self, filepath: str, format: str = "json"):
        """导出代码片段"""
        if format == "json":
            data = [s.to_dict() for s in self._snippets.values()]
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        elif format == "markdown":
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("# CodeWhisper 代码片段集合\n\n")
                for snippet in self.list_all():
                    f.write(f"## {snippet.title}\n\n")
                    f.write(f"**语言**: {snippet.language}  ")
                    f.write(f"**标签**: {', '.join(snippet.tags)}  \n\n")
                    f.write(f"**描述**: {snippet.description}\n\n")
                    f.write(f"```{snippet.language}\n")
                    f.write(snippet.code)
                    f.write(f"\n```\n\n---\n\n")
    
    def import_from(self, filepath: str, format: str = "json"):
        """导入代码片段"""
        if format == "json":
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for item in data:
                    snippet = CodeSnippet.from_dict(item)
                    snippet.id = self._generate_id(snippet.code)
                    snippet.updated_at = datetime.now().isoformat()
                    self._snippets[snippet.id] = snippet
            self._save_snippets()
    
    def count(self) -> int:
        """获取代码片段数量"""
        return len(self._snippets)