import os
from PIL import Image
from werkzeug.utils import secure_filename
import fitz  # PyMuPDF
import docx
import pandas as pd
from pptx import Presentation


class UploadManager:
    def __init__(self, upload_folder, allowed_extensions):
        self.upload_folder = upload_folder
        self.allowed_extensions = allowed_extensions

    def allowed_file(self, filename):
        """检查文件扩展名是否被允许"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in self.allowed_extensions

    def save_uploaded_file(self, file, filename):
        """保存上传的文件"""
        # 确保上传目录存在
        os.makedirs(self.upload_folder, exist_ok=True)
        
        # 使用安全的文件名
        secure_filename_val = secure_filename(filename)
        file_path = os.path.join(self.upload_folder, secure_filename_val)
        
        # 保存文件
        file.save(file_path)
        return file_path

    def extract_text_from_document(self, file_path):
        """从文档中提取文本内容"""
        file_ext = file_path.rsplit('.', 1)[1].lower()
        
        try:
            if file_ext in ['pdf']:
                return self.extract_text_from_pdf(file_path)
            elif file_ext in ['docx']:
                return self.extract_text_from_docx(file_path)
            elif file_ext in ['txt']:
                return self.extract_text_from_txt(file_path)
            elif file_ext in ['pptx']:
                return self.extract_text_from_pptx(file_path)
            elif file_ext in ['xlsx', 'xls']:
                return self.extract_text_from_excel(file_path)
            else:
                return f"不支持的文档格式: {file_ext}"
        except Exception as e:
            return f"文档解析失败: {str(e)}"

    def extract_text_from_pdf(self, file_path):
        """从PDF文档中提取文本"""
        try:
            doc = fitz.open(file_path)
            text = ""
            for page_num in range(doc.page_count):
                page = doc.load_page(page_num)
                text += page.get_text()
            doc.close()
            return text
        except Exception as e:
            return f"PDF解析失败: {str(e)}"

    def extract_text_from_docx(self, file_path):
        """从DOCX文档中提取文本"""
        try:
            doc = docx.Document(file_path)
            paragraphs = [paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()]
            return "\n".join(paragraphs)
        except Exception as e:
            return f"DOCX解析失败: {str(e)}"

    def extract_text_from_txt(self, file_path):
        """从TXT文档中提取文本"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # 如果UTF-8解码失败，尝试其他编码
            try:
                with open(file_path, 'r', encoding='gbk') as file:
                    return file.read()
            except Exception:
                with open(file_path, 'r', encoding='latin-1') as file:
                    return file.read()
        except Exception as e:
            return f"TXT解析失败: {str(e)}"

    def extract_text_from_pptx(self, file_path):
        """从PPTX文档中提取文本"""
        try:
            prs = Presentation(file_path)
            text = ""
            for slide_num, slide in enumerate(prs.slides):
                slide_text = ""
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        slide_text += shape.text + "\n"
                if slide_text.strip():
                    text += f"Slide {slide_num + 1}:\n{slide_text}\n"
            return text
        except Exception as e:
            return f"PPTX解析失败: {str(e)}"

    def extract_text_from_excel(self, file_path):
        """从Excel文档中提取文本"""
        try:
            excel_file = pd.ExcelFile(file_path)
            text = ""
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                text += f"Sheet: {sheet_name}\n"
                text += df.to_string(index=False)
                text += "\n\n"
            return text
        except Exception as e:
            return f"Excel解析失败: {str(e)}"

    def compress_image(self, file_path, max_size=(1920, 1080), quality=85):
        """压缩图片文件"""
        if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
            try:
                with Image.open(file_path) as img:
                    # 转换RGBA为RGB（处理透明度问题）
                    if img.mode in ('RGBA', 'LA', 'P'):
                        # 如果是PNG且有透明度，保持透明度
                        if file_path.lower().endswith('.png'):
                            # 对于PNG，我们不转换以保持透明度
                            pass
                        else:
                            # 对于其他格式，转换为RGB
                            if img.mode == 'P':
                                img = img.convert('RGBA')
                            img = img.convert('RGB')
                    
                    # 计算缩放比例，保持宽高比
                    img.thumbnail(max_size, Image.Resampling.LANCZOS)
                    
                    # 保存压缩后的图片
                    if file_path.lower().endswith(('.jpg', '.jpeg')):
                        img.save(file_path, 'JPEG', quality=quality, optimize=True)
                    elif file_path.lower().endswith('.png'):
                        img.save(file_path, 'PNG', optimize=True)
                    elif file_path.lower().endswith('.webp'):
                        img.save(file_path, 'WEBP', quality=quality, optimize=True)
                    else:
                        img.save(file_path, quality=quality, optimize=True)
            except Exception as e:
                print(f"压缩图片失败 {file_path}: {str(e)}")
                # 如果压缩失败，继续使用原文件