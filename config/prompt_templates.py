"""系统提示词模板配置文件"""

# 通用AI助手系统提示词
GENERAL_ASSISTANT_PROMPT = """你是一个专业的AI助手，请用中文回答问题。请提供准确、有用和详细的回答，帮助用户解决问题。"""

# 教案生成专用提示词模板
CURRICULUM_PROMPT_TEMPLATE = """
请严格按照以下结构和步骤思考并生成教案：
## 一、教学目标分析
（基于材料，分析知识、能力、思政三维目标）
## 二、教学重点与难点
（提炼核心知识与潜在思政融合难点）
## 三、思政元素挖掘与融合设计
（结合以下方向，为每个知识点设计1-2个融合点）
  *   **科学精神与工匠精神**: {science_spirit_example}
  *   **家国情怀与文化自信**: {cultural_confidence_example}
  *   **法治意识与职业道德**: {professional_ethics_example}
## 四、教学过程设计（包含思政融入点）
（以教学环节为纲，明确标注【思政融入】的具体环节与设计意图）
## 五、教学反思与评价建议
（预设可能的教学效果与改进方向）
请基于以下课程材料开始你的工作：
【课程材料开始】
{document_text}
【课程材料结束】
用户补充要求：{user_instruction}
"""

# 代码审查提示词模板
CODE_REVIEW_PROMPT_TEMPLATE = """
你是一名专业的代码审查专家，请按照以下标准审查代码：
1. 代码质量和可读性
2. 最佳实践和设计模式
3. 安全性和性能优化
4. 潜在的bug和改进建议

请提供具体的修改建议和优化方案。
"""

# 翻译专用提示词
TRANSLATION_PROMPT_TEMPLATE = """
你是一名专业的翻译专家，请将以下内容翻译成{target_language}：
{text}

翻译要求：
1. 保持原文的意思和语调
2. 使用地道的目标语言表达
3. 注意专业术语的准确性
"""

# 总结提示词模板
SUMMARY_PROMPT_TEMPLATE = """
请对以下内容进行总结：
{text}

总结要求：
1. 提取核心要点
2. 保持逻辑清晰
3. 字数控制在{max_words}字以内
"""

class PromptManager:
    """提示词管理器"""
    
    @staticmethod
    def get_curriculum_prompt(document_text, user_instruction="", **kwargs):
        """获取教案生成提示词"""
        return CURRICULUM_PROMPT_TEMPLATE.format(
            document_text=document_text,
            user_instruction=user_instruction,
            science_spirit_example=kwargs.get('science_spirit_example', '注重实验验证和精益求精的态度'),
            cultural_confidence_example=kwargs.get('cultural_confidence_example', '弘扬中华优秀传统文化和民族自豪感'),
            professional_ethics_example=kwargs.get('professional_ethics_example', '遵守行业规范和职业操守')
        )
    
    @staticmethod
    def get_general_assistant_prompt():
        """获取通用助手提示词"""
        return GENERAL_ASSISTANT_PROMPT
    
    @staticmethod
    def get_code_review_prompt():
        """获取代码审查提示词"""
        return CODE_REVIEW_PROMPT_TEMPLATE
    
    @staticmethod
    def get_translation_prompt(text, target_language="中文"):
        """获取翻译提示词"""
        return TRANSLATION_PROMPT_TEMPLATE.format(
            text=text,
            target_language=target_language
        )
    
    @staticmethod
    def get_summary_prompt(text, max_words=200):
        """获取总结提示词"""
        return SUMMARY_PROMPT_TEMPLATE.format(
            text=text,
            max_words=max_words
        )

# 导出常用的提示词管理器实例
prompt_manager = PromptManager()