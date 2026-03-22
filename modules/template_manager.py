import os
import json
import yaml
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime
import config


@dataclass
class TemplateRule:
    name: str
    value: Any
    description: str = ""
    unit: str = ""


@dataclass
class Template:
    template_id: str
    template_name: str
    template_type: str  # 期刊论文/学位论文/自定义
    description: str
    rules: Dict[str, Any]
    school: str = ""  # 学校/机构
    tags: List[str] = field(default_factory=list)  # 标签
    version: str = "1.0"  # 版本号
    author: str = ""  # 作者/来源
    source_file: str = ""  # 原始文件路径
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Template':
        return cls(
            template_id=data.get('template_id', ''),
            template_name=data.get('template_name', ''),
            template_type=data.get('template_type', '自定义'),
            description=data.get('description', ''),
            rules=data.get('rules', {}),
            school=data.get('school', ''),
            tags=data.get('tags', []),
            version=data.get('version', '1.0'),
            author=data.get('author', ''),
            source_file=data.get('source_file', ''),
            created_at=data.get('created_at', datetime.now().isoformat()),
            updated_at=data.get('updated_at', datetime.now().isoformat())
        )


class TemplateManager:
    def __init__(self, templates_dir: str = None):
        self.templates_dir = templates_dir or config.TEMPLATES_DIR
        self.templates: Dict[str, Template] = {}
        self._ensure_dir()
        self._load_builtin_templates()
        self._load_custom_templates()
    
    def _ensure_dir(self):
        os.makedirs(self.templates_dir, exist_ok=True)
    
    def _load_builtin_templates(self):
        builtin_templates = [
            {
                'template_id': 'cn_journal_standard',
                'template_name': '中文期刊标准模板',
                'template_type': '中文期刊',
                'description': '适用于中国知网、万方等中文学术期刊',
                'rules': {
                    'font_family': '宋体',
                    'font_size': 10.5,
                    'line_spacing': 1.25,
                    'margin_top': 2.0,
                    'margin_bottom': 2.0,
                    'margin_left': 2.0,
                    'margin_right': 2.0,
                    'title_font': '黑体',
                    'title_size': 18,
                    'title_bold': True,
                    'heading1_font': '黑体',
                    'heading1_size': 14,
                    'heading1_bold': True,
                    'heading2_font': '黑体',
                    'heading2_size': 12,
                    'heading2_bold': True,
                    'heading3_font': '黑体',
                    'heading3_size': 10.5,
                    'heading3_bold': True,
                    'abstract_font': '楷体',
                    'abstract_size': 9,
                    'keywords_font': '楷体',
                    'keywords_size': 9,
                    'reference_format': 'GB/T 7714',
                    'reference_font': '宋体',
                    'reference_size': 9
                }
            },
            {
                'template_id': 'cn_thesis_master',
                'template_name': '中国高校硕士学位论文模板',
                'template_type': '学位论文',
                'description': '适用于中国高校硕士学位论文',
                'rules': {
                    'font_family': '宋体',
                    'font_size': 12,
                    'line_spacing': 1.5,
                    'margin_top': 2.5,
                    'margin_bottom': 2.5,
                    'margin_left': 2.5,
                    'margin_right': 2.5,
                    'title_font': '黑体',
                    'title_size': 22,
                    'title_bold': True,
                    'heading1_font': '黑体',
                    'heading1_size': 16,
                    'heading1_bold': True,
                    'heading2_font': '黑体',
                    'heading2_size': 14,
                    'heading2_bold': True,
                    'heading3_font': '黑体',
                    'heading3_size': 12,
                    'heading3_bold': True,
                    'abstract_font': '宋体',
                    'abstract_size': 12,
                    'keywords_font': '宋体',
                    'keywords_size': 12,
                    'reference_format': 'GB/T 7714',
                    'reference_font': '宋体',
                    'reference_size': 10.5
                }
            },
            {
                'template_id': 'cn_thesis_doctor',
                'template_name': '中国高校博士学位论文模板',
                'template_type': '学位论文',
                'description': '适用于中国高校博士学位论文',
                'rules': {
                    'font_family': '宋体',
                    'font_size': 12,
                    'line_spacing': 1.5,
                    'margin_top': 3.0,
                    'margin_bottom': 3.0,
                    'margin_left': 2.5,
                    'margin_right': 2.5,
                    'title_font': '黑体',
                    'title_size': 26,
                    'title_bold': True,
                    'heading1_font': '黑体',
                    'heading1_size': 18,
                    'heading1_bold': True,
                    'heading2_font': '黑体',
                    'heading2_size': 16,
                    'heading2_bold': True,
                    'heading3_font': '黑体',
                    'heading3_size': 14,
                    'heading3_bold': True,
                    'abstract_font': '宋体',
                    'abstract_size': 12,
                    'keywords_font': '宋体',
                    'keywords_size': 12,
                    'reference_format': 'GB/T 7714',
                    'reference_font': '宋体',
                    'reference_size': 10.5
                }
            },
            {
                'template_id': 'ieee_journal',
                'template_name': 'IEEE期刊模板',
                'template_type': '国际期刊',
                'description': '适用于IEEE期刊投稿',
                'rules': {
                    'font_family': 'Times New Roman',
                    'font_size': 10,
                    'line_spacing': 1.0,
                    'margin_top': 1.9,
                    'margin_bottom': 2.54,
                    'margin_left': 1.78,
                    'margin_right': 1.78,
                    'title_font': 'Times New Roman',
                    'title_size': 24,
                    'title_bold': True,
                    'heading1_font': 'Times New Roman',
                    'heading1_size': 10,
                    'heading1_bold': True,
                    'heading2_font': 'Times New Roman',
                    'heading2_size': 10,
                    'heading2_bold': True,
                    'heading2_italic': True,
                    'heading3_font': 'Times New Roman',
                    'heading3_size': 10,
                    'heading3_italic': True,
                    'abstract_font': 'Times New Roman',
                    'abstract_size': 9,
                    'abstract_italic': True,
                    'keywords_font': 'Times New Roman',
                    'keywords_size': 9,
                    'reference_format': 'IEEE',
                    'reference_font': 'Times New Roman',
                    'reference_size': 9
                }
            },
            {
                'template_id': 'springer_journal',
                'template_name': 'Springer期刊模板',
                'template_type': '国际期刊',
                'description': '适用于Springer期刊投稿',
                'rules': {
                    'font_family': 'Times New Roman',
                    'font_size': 10,
                    'line_spacing': 1.2,
                    'margin_top': 2.5,
                    'margin_bottom': 2.5,
                    'margin_left': 2.0,
                    'margin_right': 2.0,
                    'title_font': 'Times New Roman',
                    'title_size': 16,
                    'title_bold': True,
                    'heading1_font': 'Times New Roman',
                    'heading1_size': 12,
                    'heading1_bold': True,
                    'heading2_font': 'Times New Roman',
                    'heading2_size': 11,
                    'heading2_bold': True,
                    'heading3_font': 'Times New Roman',
                    'heading3_size': 10,
                    'heading3_bold': True,
                    'abstract_font': 'Times New Roman',
                    'abstract_size': 9,
                    'keywords_font': 'Times New Roman',
                    'keywords_size': 9,
                    'reference_format': 'Springer',
                    'reference_font': 'Times New Roman',
                    'reference_size': 9
                }
            }
        ]
        
        for template_data in builtin_templates:
            template = Template.from_dict(template_data)
            self.templates[template.template_id] = template
    
    def _load_custom_templates(self):
        for filename in os.listdir(self.templates_dir):
            if filename.endswith(('.json', '.yaml', '.yml')):
                filepath = os.path.join(self.templates_dir, filename)
                try:
                    template = self._load_template_file(filepath)
                    if template:
                        self.templates[template.template_id] = template
                except Exception as e:
                    print(f"加载模板文件失败 {filename}: {e}")
    
    def _load_template_file(self, filepath: str) -> Optional[Template]:
        with open(filepath, 'r', encoding='utf-8') as f:
            if filepath.endswith('.json'):
                data = json.load(f)
            else:
                data = yaml.safe_load(f)
        
        return Template.from_dict(data)
    
    def get_template(self, template_id: str) -> Optional[Template]:
        return self.templates.get(template_id)
    
    def get_all_templates(self) -> List[Template]:
        return list(self.templates.values())
    
    def get_templates_by_type(self, template_type: str) -> List[Template]:
        return [t for t in self.templates.values() if t.template_type == template_type]
    
    def add_template(self, template: Template) -> bool:
        try:
            self.templates[template.template_id] = template
            self._save_template(template)
            return True
        except Exception as e:
            print(f"添加模板失败: {e}")
            return False
    
    def update_template(self, template_id: str, rules: Dict[str, Any] = None) -> bool:
        """更新模板（仅更新 rules）"""
        template = self.templates.get(template_id)
        if not template:
            return False
        
        if rules:
            template.rules.update(rules)
        template.updated_at = datetime.now().isoformat()
        self._save_template(template)
        return True
    
    def update_template_full(self, template: 'Template') -> bool:
        """完整更新模板"""
        if template.template_id not in self.templates:
            return False
        template.updated_at = datetime.now().isoformat()
        self.templates[template.template_id] = template
        self._save_template(template)
        return True
    
    def delete_template(self, template_id: str) -> bool:
        if template_id not in self.templates:
            return False
        
        template = self.templates[template_id]
        
        builtin_ids = ['cn_journal_standard', 'cn_thesis_master', 'cn_thesis_doctor', 
                       'ieee_journal', 'springer_journal']
        if template_id in builtin_ids:
            return False
        
        del self.templates[template_id]
        
        for ext in ['.json', '.yaml']:
            filepath = os.path.join(self.templates_dir, f"{template_id}{ext}")
            if os.path.exists(filepath):
                os.remove(filepath)
        
        return True
    
    def _save_template(self, template: Template):
        filepath = os.path.join(self.templates_dir, f"{template.template_id}.json")
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(template.to_dict(), f, ensure_ascii=False, indent=2)
    
    def create_custom_template(self, name: str, base_template_id: str = None, 
                                custom_rules: Dict[str, Any] = None) -> Template:
        import uuid
        
        template_id = f"custom_{uuid.uuid4().hex[:8]}"
        
        if base_template_id and base_template_id in self.templates:
            base_rules = self.templates[base_template_id].rules.copy()
        else:
            base_rules = config.DEFAULT_TEMPLATE_RULES.copy()
        
        if custom_rules:
            base_rules.update(custom_rules)
        
        template = Template(
            template_id=template_id,
            template_name=name,
            template_type='自定义',
            description=f'用户自定义模板 - {name}',
            rules=base_rules
        )
        
        self.add_template(template)
        return template
    
    def export_template(self, template_id: str, export_path: str) -> bool:
        template = self.templates.get(template_id)
        if not template:
            return False
        
        try:
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(template.to_dict(), f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"导出模板失败: {e}")
            return False
    
    def import_template(self, filepath: str) -> Optional[Template]:
        try:
            template = self._load_template_file(filepath)
            if template:
                template.template_id = f"imported_{template.template_id}"
                self.add_template(template)
                return template
            return None
        except Exception as e:
            print(f"导入模板失败: {e}")
            return None
    
    def create_template_from_docx(self, file_path: str, template_name: str = None, 
                                   template_type: str = "自定义", school: str = "",
                                   tags: List[str] = None) -> Optional[Template]:
        """
        从标准论文 docx 文件提取格式，生成模板
        
        Args:
            file_path: 标准论文 docx 文件路径
            template_name: 模板名称（默认从文件名提取）
            template_type: 模板类型
            school: 学校/机构
            tags: 标签列表
        
        Returns:
            生成的 Template 对象，或 None
        """
        try:
            from word_format_extractor import extract_format_from_docx
            
            # 提取格式
            format_info, format_list = extract_format_from_docx(file_path)
            
            # 生成模板名
            if not template_name:
                template_name = os.path.splitext(os.path.basename(file_path))[0]
            
            # 自动识别学校（从文件名或内容）
            if not school:
                school = self._extract_school_from_filename(template_name)
            
            # 生成 template_id
            template_id = f"extracted_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            # 构建规则
            rules = {
                'format_info': format_info,
                'format_details': [asdict(f) for f in format_list],
                'extracted_from': file_path
            }
            
            # 创建模板
            template = Template(
                template_id=template_id,
                template_name=template_name,
                template_type=template_type,
                school=school,
                tags=tags or [],
                description=f"从「{template_name}」自动提取的格式模板",
                rules=rules,
                source_file=file_path
            )
            
            self.add_template(template)
            return template
            
        except Exception as e:
            print(f"从 docx 创建模板失败: {e}")
            return None
    
    def _extract_school_from_filename(self, filename: str) -> str:
        """从文件名中提取学校名"""
        # 常见学校名
        schools = [
            '清华大学', '北京大学', '浙江大学', '复旦大学', '上海交通大学',
            '南京大学', '武汉大学', '华中科技大学', '中山大学', '西安交通大学',
            '哈尔滨工业大学', '北京航空航天大学', '同济大学', '天津大学', '东南大学',
            '北京理工大学', '中国人民大学', '南开大学', '厦门大学', '山东大学',
            '中南大学', '湖南大学', '国防科技大学', '电子科技大学', '四川大学',
            '重庆大学', '大连理工大学', '东北大学', '吉林大学', '兰州大学'
        ]
        
        for school in schools:
            if school in filename:
                return school

        # 提取可能的城市名作为学校
        return ""

    def fetch_remote_templates(self, repo_url: str = "https://api.github.com/repos/taobaoaz/paper-formatter-templates/contents/templates") -> List[Dict[str, Any]]:
        """
        从 GitHub 模板仓库获取模板列表

        Args:
            repo_url: GitHub API 路径

        Returns:
            模板信息列表
        """
        try:
            import requests
            response = requests.get(repo_url, timeout=30)
            if response.status_code == 200:
                contents = response.json()
                templates = []
                for item in contents:
                    if item['type'] == 'file' and item['name'].endswith('.json'):
                        # 获取文件内容
                        raw_url = item['download_url']
                        file_response = requests.get(raw_url, timeout=30)
                        if file_response.status_code == 200:
                            try:
                                template_data = file_response.json()
                                templates.append({
                                    'name': template_data.get('template_name', item['name']),
                                    'school': template_data.get('school', ''),
                                    'type': template_data.get('template_type', '自定义'),
                                    'tags': template_data.get('tags', []),
                                    'download_url': raw_url,
                                    'source': template_data.get('source', '')
                                })
                            except:
                                pass
                return templates
            return []
        except Exception as e:
            print(f"获取远程模板失败: {e}")
            return []

    def download_and_import_template(self, download_url: str, template_name: str = None) -> Optional[Template]:
        """
        从 URL 下载并导入模板

        Args:
            download_url: 模板文件下载 URL
            template_name: 模板名称

        Returns:
            导入的 Template 对象
        """
        try:
            import requests
            response = requests.get(download_url, timeout=30)
            if response.status_code == 200:
                template_data = response.json()
                template = Template.from_dict(template_data)
                # 生成新 ID 避免冲突
                template.template_id = f"github_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                self.add_template(template)
                return template
            return None
        except Exception as e:
            print(f"下载导入模板失败: {e}")
            return None

    def get_issue_template(self, template_id: str, issue_type: str = "问题报告") -> tuple:
        """
        获取报告问题的预填信息（用于打开 GitHub Issues 页面）

        Returns:
            (title, body) - GitHub Issue 的标题和内容
        """
        template = self.get_template(template_id)
        if not template:
            return None, None

        title = f"[{issue_type}] {template.template_name} - {template.school or '通用'}"

        body = f"""## 模板信息
- **名称**: {template.template_name}
- **学校**: {template.school or '未指定'}
- **类型**: {template.template_type}
- **版本**: {template.version}
- **ID**: {template.template_id}

## 问题描述
（请在此描述您遇到的问题）

## 建议纠正
（如果有纠正建议，请在此填写）

---
*通过论文排版优化器提交*"""

        return title, body


