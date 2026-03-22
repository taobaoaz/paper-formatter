"""
模板编辑对话框（重构版）
使用 TemplateManager 替代 TemplateEditor
集成智能 docx 格式识别
"""

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QListWidget, QListWidgetItem, QFileDialog, QMessageBox,
                             QGroupBox, QFormLayout, QLineEdit, QTextEdit, QComboBox,
                             QTabWidget, QWidget, QInputDialog, QProgressDialog)
from PyQt5.QtCore import Qt
from template_manager import TemplateManager, Template
import os
import json
import requests


class TemplateEditorDialog(QDialog):
    """模板编辑对话框（基于 TemplateManager）"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('📝 模板管理')
        self.setMinimumSize(900, 650)
        
        self.template_manager = TemplateManager()

        self.init_ui()
        self.load_templates()

    def _get_config_path(self):
        """获取配置文件路径"""
        config_dir = os.path.join(os.path.expanduser("~"), ".paper_formatter")
        os.makedirs(config_dir, exist_ok=True)
        return os.path.join(config_dir, "config.json")

    def _get_saved_token(self):
        """获取保存的 Token"""
        try:
            config_path = self._get_config_path()
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    return config.get('github_token', '')
        except:
            pass
        return ''

    def _save_token(self, token):
        """保存 Token"""
        try:
            config_path = self._get_config_path()
            config = {}
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            config['github_token'] = token
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            QMessageBox.information(self, '成功', 'Token 已保存！')
        except Exception as e:
            QMessageBox.critical(self, '错误', f'保存失败：{e}')

    def _submit_to_github(self, template_name, school, issue_body, token):
        """后台提交到 GitHub"""
        from PyQt5.QtWidgets import QMessageBox
        try:
            headers = {
                "Authorization": f"token {token}",
                "Accept": "application/vnd.github.v3+json",
                "Content-Type": "application/json"
            }
            data = {
                "title": f"[模板提交] {template_name} - {school}",
                "body": issue_body,
                "labels": ["template-submission"]
            }

            response = requests.post(
                "https://api.github.com/repos/taobaoaz/paper-formatter-templates/issues",
                json=data,
                headers=headers,
                timeout=30
            )

            if response.status_code == 201:
                QMessageBox.information(
                    self,
                    '✅ 提交成功',
                    f'模板「{template_name}」已成功提交！\n\n'
                    '管理员审核后会决定是否合并到仓库。'
                )
            elif response.status_code == 401:
                QMessageBox.warning(
                    self,
                    '❌ Token 无效',
                    'GitHub Token 无效，请检查后重新设置。'
                )
            else:
                QMessageBox.warning(
                    self,
                    '❌ 提交失败',
                    f'提交失败，状态码：{response.status_code}\n'
                    f'请稍后重试或检查 Token 权限。'
                )

        except requests.exceptions.RequestException as e:
            QMessageBox.critical(self, '❌ 网络错误', f'网络请求失败：{e}')
        except Exception as e:
            QMessageBox.critical(self, '❌ 错误', f'提交失败：{e}')
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 顶部说明
        info_label = QLabel('💡 提示：上传标准论文文件，系统将自动识别格式并生成模板')
        info_label.setStyleSheet('color: #666; padding: 5px; background-color: #f5f5f5; border-radius: 5px;')
        layout.addWidget(info_label)

        # 设置 GitHub Token
        settings_layout = QHBoxLayout()
        token_edit = QLineEdit()
        token_edit.setPlaceholderText('GitHub Token（用于自动提交模板）')
        token_edit.setText(self._get_saved_token())
        token_edit.setEchoMode(QLineEdit.Password)
        token_edit.setMinimumWidth(300)
        settings_layout.addWidget(QLabel('🔑 Token:'))
        settings_layout.addWidget(token_edit, 1)
        save_token_btn = QPushButton('💾 保存')
        save_token_btn.setStyleSheet('background-color: #4CAF50; color: white; padding: 5px 10px;')
        save_token_btn.clicked.connect(lambda: self._save_token(token_edit.text()))
        settings_layout.addWidget(save_token_btn)
        layout.addLayout(settings_layout)
        
        # 创建左右分栏
        main_layout = QHBoxLayout()
        
        # 左侧：模板列表
        left_panel = self.create_left_panel()
        main_layout.addWidget(left_panel, 1)
        
        # 右侧：模板编辑
        right_panel = self.create_right_panel()
        main_layout.addWidget(right_panel, 2)
        
        layout.addLayout(main_layout)
        
        # 底部按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        upload_docx_btn = QPushButton('📄 上传论文(智能识别)')
        upload_docx_btn.setStyleSheet('background-color: #4CAF50; color: white; padding: 8px 16px;')
        upload_docx_btn.clicked.connect(self.upload_docx_smart)
        button_layout.addWidget(upload_docx_btn)

        download_btn = QPushButton('📥 下载模板')
        download_btn.setStyleSheet('background-color: #2196F3; color: white; padding: 8px 16px;')
        download_btn.clicked.connect(self.download_from_repository)
        button_layout.addWidget(download_btn)

        submit_template_btn = QPushButton('📤 提交模板')
        submit_template_btn.setStyleSheet('background-color: #9C27B0; color: white; padding: 8px 16px;')
        submit_template_btn.clicked.connect(self.submit_template_to_repo)
        button_layout.addWidget(submit_template_btn)

        new_btn = QPushButton('➕ 新建空模板')
        new_btn.clicked.connect(self.create_new_template)
        button_layout.addWidget(new_btn)
        
        import_btn = QPushButton('📥 导入模板')
        import_btn.clicked.connect(self.import_template)
        button_layout.addWidget(import_btn)
        
        export_btn = QPushButton('📤 导出模板')
        export_btn.clicked.connect(self.export_template)
        button_layout.addWidget(export_btn)

        report_btn = QPushButton('📝 报告问题')
        report_btn.setStyleSheet('color: #FF9800; padding: 8px 16px;')
        report_btn.clicked.connect(self.report_template_issue)
        button_layout.addWidget(report_btn)

        delete_btn = QPushButton('🗑️ 删除')
        delete_btn.setStyleSheet('color: #f44336;')
        delete_btn.clicked.connect(self.delete_template)
        button_layout.addWidget(delete_btn)
        
        close_btn = QPushButton('❌ 关闭')
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
    
    def create_left_panel(self):
        """创建左侧面板"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 搜索框
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText('🔍 搜索模板...')
        self.search_edit.textChanged.connect(self.filter_templates)
        layout.addWidget(self.search_edit)
        
        # 筛选下拉框
        filter_layout = QHBoxLayout()
        self.type_filter = QComboBox()
        self.type_filter.addItems(['全部类型', '学位论文', '期刊论文', '会议论文', '自定义'])
        self.type_filter.currentTextChanged.connect(self.filter_templates)
        filter_layout.addWidget(QLabel('类型:'))
        filter_layout.addWidget(self.type_filter)
        filter_layout.addStretch()
        layout.addLayout(filter_layout)
        
        self.school_filter = QComboBox()
        self.school_filter.addItem('全部学校')
        self.school_filter.currentTextChanged.connect(self.filter_templates)
        filter_layout2 = QHBoxLayout()
        filter_layout2.addWidget(QLabel('学校:'))
        filter_layout2.addWidget(self.school_filter)
        filter_layout2.addStretch()
        layout.addLayout(filter_layout2)
        
        # 模板列表
        group = QGroupBox('📋 模板列表')
        group_layout = QVBoxLayout(group)
        
        self.template_list = QListWidget()
        self.template_list.currentItemChanged.connect(self.on_template_selected)
        self.template_list.itemDoubleClicked.connect(self.on_template_double_clicked)
        group_layout.addWidget(self.template_list)
        
        layout.addWidget(group)
        
        # 模板统计
        self.count_label = QLabel('模板数：0')
        self.count_label.setStyleSheet('color: #666; font-size: 12px;')
        layout.addWidget(self.count_label)
        
        return panel
    
    def create_right_panel(self):
        """创建右侧面板"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 创建标签页
        self.tabs = QTabWidget()
        self.tabs.setEnabled(False)  # 初始禁用
        
        # 基本信息页
        basic_page = self.create_basic_page()
        self.tabs.addTab(basic_page, '📋 基本信息')
        
        # 格式预览页
        format_page = self.create_format_preview_page()
        self.tabs.addTab(format_page, '📐 格式预览')
        
        # 封面声明页
        cover_page = self.create_cover_page()
        self.tabs.addTab(cover_page, '📘 封面声明')
        
        layout.addWidget(self.tabs)
        
        return panel
    
    def create_basic_page(self):
        """创建基本信息页"""
        page = QWidget()
        layout = QFormLayout(page)
        layout.setSpacing(10)
        layout.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        
        # 模板名称
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText('输入模板名称')
        layout.addRow('模板名称*:', self.name_edit)
        
        # 适用学校
        self.school_edit = QLineEdit()
        self.school_edit.setPlaceholderText('例如：清华大学')
        layout.addRow('适用学校:', self.school_edit)
        
        # 模板类型
        self.type_combo = QComboBox()
        self.type_combo.addItems(['自定义', '学位论文', '期刊论文', '会议论文'])
        layout.addRow('模板类型:', self.type_combo)
        
        # 版本号
        self.version_edit = QLineEdit()
        self.version_edit.setText('1.0')
        self.version_edit.setPlaceholderText('例如：1.0')
        layout.addRow('版本号:', self.version_edit)
        
        # 作者/来源
        self.author_edit = QLineEdit()
        self.author_edit.setPlaceholderText('模板作者或来源')
        layout.addRow('作者/来源:', self.author_edit)
        
        # 标签
        self.tags_edit = QLineEdit()
        self.tags_edit.setPlaceholderText('用逗号分隔，例如：清华,论文,2024')
        layout.addRow('标签:', self.tags_edit)
        
        # 描述
        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(80)
        self.desc_edit.setPlaceholderText('模板描述...')
        layout.addRow('模板描述:', self.desc_edit)
        
        return page
    
    def create_format_preview_page(self):
        """创建格式预览页"""
        page = QWidget()
        layout = QVBoxLayout(page)
        
        self.format_preview = QTextEdit()
        self.format_preview.setReadOnly(True)
        self.format_preview.setPlaceholderText('选择模板后可预览提取的格式信息...')
        layout.addWidget(self.format_preview)
        
        return page
    
    def create_cover_page(self):
        """创建封面声明页"""
        page = QWidget()
        layout = QVBoxLayout(page)
        
        info_label = QLabel('💡 封面和声明页配置可在主界面的"封面声明配置"中进行')
        info_label.setStyleSheet('color: #666; padding: 10px; background-color: #f0f0f0; border-radius: 5px;')
        layout.addWidget(info_label)
        
        layout.addStretch()
        
        return page
    
    def load_templates(self):
        """加载模板列表"""
        self.template_list.clear()
        
        # 更新学校筛选下拉框
        schools = set()
        for t in self.template_manager.templates.values():
            if t.school:
                schools.add(t.school)
        self.school_filter.blockSignals(True)
        current = self.school_filter.currentText()
        self.school_filter.clear()
        self.school_filter.addItem('全部学校')
        self.school_filter.addItems(sorted(schools))
        if current in schools:
            self.school_filter.setCurrentText(current)
        self.school_filter.blockSignals(False)
        
        # 加载模板
        templates = list(self.template_manager.templates.values())
        templates.sort(key=lambda t: t.created_at, reverse=True)
        
        for template in templates:
            self.add_template_to_list(template)
        
        # 更新统计
        self.count_label.setText(f'模板数：{len(templates)}')
    
    def add_template_to_list(self, template: Template):
        """添加模板到列表"""
        item_text = f"{template.template_name}"
        if template.school:
            item_text += f" [{template.school}]"
        if template.template_type:
            item_text += f" ({template.template_type})"
        
        item = QListWidgetItem(item_text)
        item.setData(Qt.UserRole, template.template_id)
        
        # 设置提示
        tips = []
        tips.append(f"ID: {template.template_id}")
        tips.append(f"创建: {template.created_at[:10] if template.created_at else 'N/A'}")
        if template.school:
            tips.append(f"学校: {template.school}")
        if template.tags:
            tips.append(f"标签: {', '.join(template.tags)}")
        if template.author:
            tips.append(f"作者: {template.author}")
        item.setToolTip('\n'.join(tips))
        
        self.template_list.addItem(item)
    
    def filter_templates(self):
        """筛选模板"""
        search_text = self.search_edit.text().lower()
        type_filter = self.type_filter.currentText()
        school_filter = self.school_filter.currentText()
        
        self.template_list.clear()
        
        for template in self.template_manager.templates.values():
            # 搜索筛选
            if search_text and search_text not in template.template_name.lower():
                if template.school and search_text not in template.school.lower():
                    continue
            
            # 类型筛选
            if type_filter != '全部类型' and template.template_type != type_filter:
                continue
            
            # 学校筛选
            if school_filter != '全部学校' and template.school != school_filter:
                continue
            
            self.add_template_to_list(template)
    
    def on_template_selected(self, current, previous):
        """模板选择事件"""
        if not current:
            self.current_template_id = None
            self.current_template = None
            self.tabs.setEnabled(False)
            self.clear_form()
            return
        
        template_id = current.data(Qt.UserRole)
        self.current_template_id = template_id
        self.current_template = self.template_manager.get_template(template_id)
        
        if self.current_template:
            self.load_template_to_ui(self.current_template)
            self.tabs.setEnabled(True)
    
    def on_template_double_clicked(self, item):
        """双击模板"""
        self.accept()
    
    def load_template_to_ui(self, template: Template):
        """加载模板数据到 UI"""
        self.name_edit.setText(template.template_name)
        self.school_edit.setText(template.school or '')
        self.type_combo.setCurrentText(template.template_type or '自定义')
        self.version_edit.setText(template.version or '1.0')
        self.author_edit.setText(template.author or '')
        self.tags_edit.setText(', '.join(template.tags) if template.tags else '')
        self.desc_edit.setPlainText(template.description or '')
        
        # 加载格式预览
        self.load_format_preview(template)
    
    def load_format_preview(self, template: Template):
        """加载格式预览"""
        preview = []
        preview.append(f"📄 模板名称: {template.template_name}")
        if template.school:
            preview.append(f"🏫 学校: {template.school}")
        preview.append(f"📁 类型: {template.template_type}")
        preview.append(f"🏷️ 标签: {', '.join(template.tags) if template.tags else '无'}")
        preview.append(f"👤 作者: {template.author or '未知'}")
        preview.append(f"📌 版本: {template.version}")
        preview.append("")
        
        if template.rules:
            format_info = template.rules.get('format_info', {})
            if format_info:
                preview.append("=== 格式信息 ===")
                for key, value in format_info.items():
                    preview.append(f"  {key}: {value}")
            
            format_details = template.rules.get('format_details', [])
            if format_details:
                preview.append(f"\n=== 提取的样式数: {len(format_details)} ===")
                for detail in format_details[:10]:  # 只显示前10个
                    preview.append(f"  • {detail.get('element_type', 'unknown')}: {detail.get('font_name', '')} {detail.get('font_size', '')}pt")
                if len(format_details) > 10:
                    preview.append(f"  ... 还有 {len(format_details) - 10} 个样式")
        
        if template.source_file:
            preview.append(f"\n📂 源文件: {template.source_file}")
        
        self.format_preview.setPlainText('\n'.join(preview))
    
    def clear_form(self):
        """清空表单"""
        self.name_edit.clear()
        self.school_edit.clear()
        self.type_combo.setCurrentIndex(0)
        self.version_edit.setText('1.0')
        self.author_edit.clear()
        self.tags_edit.clear()
        self.desc_edit.clear()
        self.format_preview.clear()
    
    def upload_docx_smart(self):
        """上传标准论文 - 智能识别"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            '选择标准论文文件（系统将自动识别格式）',
            '',
            'Word 文档 (*.docx)'
        )
        
        if not file_path:
            return
        
        # 显示进度
        progress = QProgressDialog('正在识别论文格式...', '取消', 0, 100, self)
        progress.setWindowTitle('智能识别')
        progress.setModal(True)
        progress.show()
        
        try:
            progress.setValue(30)
            
            # 智能创建模板
            template = self.template_manager.create_template_from_docx(file_path)
            
            progress.setValue(80)
            
            if template:
                progress.setValue(100)
                progress.close()
                
                # 询问用户是否编辑
                reply = QMessageBox.question(
                    self,
                    '识别成功',
                    f'✅ 模板「{template.template_name}」创建成功！\n\n'
                    f'学校：{template.school or "未识别"}\n'
                    f'类型：{template.template_type}\n'
                    f'提取样式：{len(template.rules.get("format_details", []))} 种\n\n'
                    f'是否现在编辑模板信息？',
                    QMessageBox.Yes | QMessageBox.No
                )
                
                if reply == QMessageBox.Yes:
                    # 选中新创建的模板
                    self.load_templates()
                    for i in range(self.template_list.count()):
                        item = self.template_list.item(i)
                        if item.data(Qt.UserRole) == template.template_id:
                            self.template_list.setCurrentItem(item)
                            self.name_edit.setFocus()
                            break
                else:
                    self.load_templates()
            else:
                progress.close()
                QMessageBox.warning(self, '识别失败', '无法从文件识别格式，请检查文件是否有效。')
        
        except Exception as e:
            progress.close()
            QMessageBox.critical(self, '错误', f'识别过程出错：{e}')
    
    def create_new_template(self):
        """创建新模板"""
        from datetime import datetime
        
        template_id = f"manual_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        template = Template(
            template_id=template_id,
            template_name='新模板',
            template_type='自定义',
            description='',
            rules={},
            school='',
            tags=[],
            version='1.0',
            author='',
            source_file=''
        )
        
        self.template_manager.add_template(template)
        self.load_templates()
        
        # 选中新模板
        for i in range(self.template_list.count()):
            item = self.template_list.item(i)
            if item.data(Qt.UserRole) == template_id:
                self.template_list.setCurrentItem(item)
                break
        
        self.name_edit.setFocus()
        self.name_edit.selectAll()

    def download_from_repository(self):
        """从模板仓库下载"""
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QListWidget, QProgressBar, QMessageBox
        from PyQt5.QtCore import Qt

        # 创建下载对话框
        dialog = QDialog(self)
        dialog.setWindowTitle('📥 从模板仓库下载')
        dialog.setMinimumSize(600, 450)

        layout = QVBoxLayout(dialog)

        # 说明
        info = QLabel('从 GitHub 模板仓库下载格式模板（来源：paper-formatter-templates）')
        info.setStyleSheet('color: #666; padding: 5px;')
        layout.addWidget(info)

        # 模板列表
        list_label = QLabel('可用模板：')
        layout.addWidget(list_label)

        template_list = QListWidget()
        layout.addWidget(template_list)

        # 进度条
        progress = QProgressBar()
        progress.setVisible(False)
        layout.addWidget(progress)

        # 状态标签
        status_label = QLabel()
        status_label.setStyleSheet('color: #666; font-size: 12px;')
        layout.addWidget(status_label)

        # 按钮
        btn_layout = QVBoxLayout()
        download_btn = QPushButton('⬇️ 下载选中模板')
        download_btn.setStyleSheet('background-color: #4CAF50; color: white; padding: 8px;')

        def on_download():
            current = template_list.currentItem()
            if not current:
                QMessageBox.warning(dialog, '提示', '请先选择一个模板')
                return

            data = current.data(Qt.UserRole)
            if not data:
                return

            progress.setVisible(True)
            progress.setRange(0, 0)
            status_label.setText(f'正在下载: {data["name"]}...')
            dialog.repaint()

            try:
                template = self.template_manager.download_and_import_template(
                    data['download_url'],
                    data['name']
                )
                progress.setRange(0, 1)
                progress.setVisible(False)

                if template:
                    self.load_templates()
                    QMessageBox.information(dialog, '成功', f'模板「{template.template_name}」下载成功！')
                    status_label.setText(f'✓ 已下载: {template.template_name}')
                else:
                    QMessageBox.warning(dialog, '失败', '模板下载失败')
            except Exception as e:
                progress.setVisible(False)
                QMessageBox.critical(dialog, '错误', f'下载失败：{e}')

        download_btn.clicked.connect(on_download)
        btn_layout.addWidget(download_btn)

        close_btn = QPushButton('❌ 关闭')
        close_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

        # 加载模板列表
        def load_remote_templates():
            status_label.setText('正在获取模板列表...')
            progress.setVisible(True)
            progress.setRange(0, 0)
            dialog.repaint()

            templates = self.template_manager.fetch_remote_templates()

            progress.setVisible(False)

            if templates:
                for t in templates:
                    item_text = f"{t['name']}"
                    if t.get('school'):
                        item_text += f" [{t['school']}]"
                    item_text += f" ({t.get('type', '自定义')})"
                    if t.get('tags'):
                        item_text += f" {' '.join(['#'+tag for tag in t['tags'][:3]])}"

                    item = QListWidgetItem(item_text)
                    item.setData(Qt.UserRole, t)
                    template_list.addItem(item)

                status_label.setText(f'共 {len(templates)} 个模板')
            else:
                status_label.setText('获取失败，请检查网络连接')

        load_remote_templates()

        dialog.exec_()

    def import_template(self):
        """导入模板（JSON文件）"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            '导入模板',
            '',
            'JSON 模板 (*.json)'
        )
        
        if not file_path:
            return
        
        try:
            template = self.template_manager.import_template(file_path)
            if template:
                self.load_templates()
                QMessageBox.information(self, '成功', f'模板「{template.template_name}」导入成功！')
            else:
                QMessageBox.warning(self, '失败', '模板导入失败，请检查文件格式。')
        except Exception as e:
            QMessageBox.critical(self, '错误', f'导入失败：{e}')
    
    def export_template(self):
        """导出模板"""
        if not self.current_template_id:
            QMessageBox.warning(self, '提示', '请先选择要导出的模板。')
            return
        
        default_name = f"{self.current_template.template_name}.json"
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            '导出模板',
            default_name,
            'JSON 模板 (*.json)'
        )
        
        if not file_path:
            return
        
        try:
            if self.template_manager.export_template(self.current_template_id, file_path):
                QMessageBox.information(self, '成功', f'模板已导出至：{file_path}')
            else:
                QMessageBox.warning(self, '失败', '模板导出失败。')
        except Exception as e:
            QMessageBox.critical(self, '错误', f'导出失败：{e}')
    
    def delete_template(self):
        """删除模板"""
        if not self.current_template_id:
            QMessageBox.warning(self, '提示', '请先选择要删除的模板。')
            return
        
        reply = QMessageBox.question(
            self,
            '确认删除',
            f'确定要删除模板「{self.current_template.template_name}」吗？',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if self.template_manager.delete_template(self.current_template_id):
                self.current_template_id = None
                self.current_template = None
                self.tabs.setEnabled(False)
                self.clear_form()
                self.load_templates()
                QMessageBox.information(self, '成功', '模板已删除')
    
    def save_current_template(self):
        """保存当前模板"""
        if not self.current_template_id:
            return
        
        try:
            # 更新模板数据
            self.current_template.template_name = self.name_edit.text() or '未命名'
            self.current_template.school = self.school_edit.text()
            self.current_template.template_type = self.type_combo.currentText()
            self.current_template.version = self.version_edit.text() or '1.0'
            self.current_template.author = self.author_edit.text()
            self.current_template.tags = [t.strip() for t in self.tags_edit.text().split(',') if t.strip()]
            self.current_template.description = self.desc_edit.toPlainText()
            
            # 保存
            if self.template_manager.update_template_full(self.current_template):
                self.load_templates()
                QMessageBox.information(self, '成功', '模板已保存')
            else:
                QMessageBox.warning(self, '失败', '模板保存失败。')
        except Exception as e:
            QMessageBox.critical(self, '错误', f'保存失败：{e}')
    
    def get_selected_template(self):
        """获取选中的模板"""
        return self.current_template

    def submit_template_to_repo(self):
        """提交模板到 GitHub 仓库"""
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QTextEdit, QComboBox, QLineEdit, QFileDialog
        from PyQt5.QtCore import QUrl
        from PyQt5.QtGui import QGuiApplication

        # 先让用户选择：提交已有模板 还是 上传新文件
        choice_dialog = QDialog(self)
        choice_dialog.setWindowTitle('📤 提交模板')
        choice_dialog.setMinimumSize(400, 200)
        layout = QVBoxLayout(choice_dialog)

        info = QLabel('请选择提交方式：')
        info.setStyleSheet('font-size: 14px; font-weight: bold;')
        layout.addWidget(info)

        btn1 = QPushButton('📄 提交已有模板（从列表选择）')
        btn1.setStyleSheet('padding: 15px; background-color: #667eea; color: white;')

        btn2 = QPushButton('📝 上传新文件（创建并提交）')
        btn2.setStyleSheet('padding: 15px; background-color: #4CAF50; color: white;')

        layout.addWidget(btn1)
        layout.addWidget(btn2)

        template = None

        def on_choice1():
            choice_dialog.accept()
            if not self.current_template_id:
                QMessageBox.warning(self, '提示', '请先选择一个模板。')
                return
            template = self.current_template
            self._do_submit_template(template)

        def on_choice2():
            choice_dialog.accept()
            # 上传新文件
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                '选择论文文件（系统将自动识别格式）',
                '',
                'Word 文档 (*.docx)'
            )
            if not file_path:
                return

            # 智能创建模板
            progress = QProgressDialog('正在识别格式...', '取消', 0, 100, self)
            progress.setModal(True)
            progress.show()

            try:
                from datetime import datetime
                template = self.template_manager.create_template_from_docx(file_path)
                progress.close()
                if template:
                    self.load_templates()
                    self._do_submit_template(template)
                else:
                    QMessageBox.warning(self, '失败', '无法识别文件格式')
            except Exception as e:
                progress.close()
                QMessageBox.critical(self, '错误', f'识别失败：{e}')

        btn1.clicked.connect(on_choice1)
        btn2.clicked.connect(on_choice2)

        choice_dialog.exec_()

    def _do_submit_template(self, template):
        """执行提交模板的UI"""
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QTextEdit, QComboBox, QLineEdit
        from PyQt5.QtCore import QUrl
        from PyQt5.QtGui import QGuiApplication

        dialog = QDialog(self)
        dialog.setWindowTitle(f'📤 提交模板 - {template.template_name}')
        dialog.setMinimumSize(550, 500)
        layout = QVBoxLayout(dialog)

        # 说明
        info = QLabel(f'将「{template.template_name}」提交到 GitHub 模板仓库')
        info.setStyleSheet('color: #666; padding: 5px;')
        layout.addWidget(info)

        # 学校名称
        school_label = QLabel('学校名称：')
        layout.addWidget(school_label)
        school_edit = QLineEdit()
        school_edit.setText(template.school or '')
        school_edit.setPlaceholderText('例如：清华大学')
        layout.addWidget(school_edit)

        # 模板类型
        type_label = QLabel('模板类型：')
        layout.addWidget(type_label)
        type_combo = QComboBox()
        type_combo.addItems(['学位论文', '期刊论文', '会议论文', '其他'])
        if template.template_type in ['学位论文', '期刊论文', '会议论文', '其他']:
            type_combo.setCurrentText(template.template_type)
        layout.addWidget(type_combo)

        # 适用层次
        level_label = QLabel('适用层次（可多选）：')
        layout.addWidget(level_label)
        level_edit = QLineEdit()
        level_edit.setPlaceholderText('例如：本科,硕士,博士')
        layout.addWidget(level_edit)

        # 来源说明
        source_label = QLabel('模板来源：')
        layout.addWidget(source_label)
        source_edit = QTextEdit()
        source_edit.setMaximumHeight(60)
        source_edit.setPlaceholderText('请说明模板的来源（如：学校官方发布、个人整理等）...')
        layout.addWidget(source_edit)

        # 提交说明
        note_label = QLabel('提交说明：')
        layout.addWidget(note_label)
        note_edit = QTextEdit()
        note_edit.setMaximumHeight(80)
        note_edit.setPlaceholderText('请说明模板的特点或注意事项...')
        layout.addWidget(note_edit)

        # 按钮
        btn_layout = QVBoxLayout()
        submit_btn = QPushButton('✅ 后台提交模板')
        submit_btn.setStyleSheet('background-color: #9C27B0; color: white; padding: 10px 16px;')

        def on_submit():
            school = school_edit.text().strip()
            if not school:
                QMessageBox.warning(dialog, '提示', '请填写学校名称')
                return

            desc = note_edit.toPlainText().strip() or '用户提交'

            # 构建提交内容
            template_json = {
                "template_id": template.template_id,
                "template_name": template.template_name,
                "school": school,
                "template_type": type_combo.currentText(),
                "level": [l.strip() for l in level_edit.text().split(',') if l.strip()],
                "tags": template.tags or [],
                "version": template.version,
                "author": template.author or '用户提交',
                "source": source_edit.toPlainText().strip(),
                "description": desc,
                "rules": template.rules,
                "source_file": template.source_file
            }

            import json
            issue_body = f"""## 模板提交

### 模板信息
- **名称**: {template.template_name}
- **学校**: {school}
- **类型**: {type_combo.currentText()}
- **层次**: {level_edit.text() or '未指定'}
- **来源**: {source_edit.toPlainText().strip() or '用户提交'}

### 说明
{desc}

### 模板 JSON
```json
{json.dumps(template_json, ensure_ascii=False, indent=2)}
```

---
*通过论文排版优化器提交*"""

            # 获取 Token
            token = self._get_saved_token()
            if not token:
                QMessageBox.warning(dialog, '提示', '请先在顶部设置 GitHub Token')
                return

            # 后台提交
            dialog.reject()
            self._submit_to_github(template.template_name, school, issue_body, token)

        submit_btn.clicked.connect(on_submit)
        btn_layout.addWidget(submit_btn)

        cancel_btn = QPushButton('❌ 取消')
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        dialog.exec_()

    def report_template_issue(self):
        """报告模板问题 - 打开 GitHub Issues 页面"""
        if not self.current_template_id:
            QMessageBox.warning(self, '提示', '请先选择要报告的模板。')
            return

        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QTextEdit, QComboBox
        from PyQt5.QtCore import QUrl
        from PyQt5.QtGui import QGuiApplication

        template = self.current_template

        dialog = QDialog(self)
        dialog.setWindowTitle(f'📝 报告问题 - {template.template_name}')
        dialog.setMinimumSize(500, 450)
        layout = QVBoxLayout(dialog)

        # 说明
        info = QLabel(f'报告「{template.template_name}」的问题或纠正建议')
        info.setStyleSheet('color: #666; padding: 5px;')
        layout.addWidget(info)

        # 问题类型
        type_label = QLabel('问题类型：')
        layout.addWidget(type_label)
        type_combo = QComboBox()
        type_combo.addItems([
            '格式不正确',
            '缺少必要元素',
            '样式错误',
            '内容过时',
            '其他问题'
        ])
        layout.addWidget(type_combo)

        # 问题描述
        desc_label = QLabel('问题描述：')
        layout.addWidget(desc_label)
        desc_edit = QTextEdit()
        desc_edit.setPlaceholderText('请详细描述问题...')
        layout.addWidget(desc_edit)

        # 纠正建议
        fix_label = QLabel('纠正建议（可选）：')
        layout.addWidget(fix_label)
        fix_edit = QTextEdit()
        fix_edit.setPlaceholderText('如果有纠正建议，请填写...')
        layout.addWidget(fix_edit)

        # 按钮
        btn_layout = QVBoxLayout()
        submit_btn = QPushButton('✅ 提交报告（打开 GitHub）')
        submit_btn.setStyleSheet('background-color: #4CAF50; color: white; padding: 8px 16px;')

        def on_submit():
            desc = desc_edit.toPlainText().strip()
            if not desc:
                QMessageBox.warning(dialog, '提示', '请填写问题描述')
                return

            # 构建 Issue 内容
            issue_body = f"""**问题类型**: {type_combo.currentText()}

**问题描述**:
{desc}
"""
            if fix_edit.toPlainText().strip():
                issue_body += f"""
**纠正建议**:
{fix_edit.toPlainText().strip()}
"""
            issue_body += f"""
---
**模板信息**:
- 名称: {template.template_name}
- 学校: {template.school or '未指定'}
- 类型: {template.template_type}
- 版本: {template.version}
- ID: {template.template_id}

*通过论文排版优化器提交*"""

            # 复制到剪贴板
            clipboard = QGuiApplication.clipboard()
            clipboard.setText(issue_body)

            # 打开 GitHub Issues 页面
            issue_url = f"https://github.com/taobaoaz/paper-formatter-templates/issues/new?title={type_combo.currentText()} - {template.template_name}&labels=template-issue"
            QDesktopServices.openUrl(QUrl(issue_url))

            QMessageBox.information(
                dialog, '已复制到剪贴板',
                '已将问题内容复制到剪贴板。\n'
                '请在打开的 GitHub 页面中粘贴内容，然后提交。'
            )
            dialog.accept()

        submit_btn.clicked.connect(on_submit)
        btn_layout.addWidget(submit_btn)

        cancel_btn = QPushButton('❌ 取消')
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        dialog.exec_()
