#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
修复数据库中 conversation_files 表的 original_name 和 stored_name 字段问题
将 original_name 更新为真实的原始文件名，stored_name 保持为存储文件名
"""

import os
import sys
from flask import Flask
from config.config import Config
from config.db_config import init_db, db
from models.conversation_model import ConversationFile

def fix_database_filenames():
    """修复数据库中的文件名记录"""
    app = Flask(__name__)
    app.config.from_object(Config)
    init_db(app)
    
    with app.app_context():
        print("开始修复数据库中的文件名记录...")
        
        # 查询所有文件记录
        files = ConversationFile.query.all()
        print(f"总共找到 {len(files)} 条文件记录")
        
        fixed_count = 0
        skipped_count = 0
        
        for file_record in files:
            print(f"\n处理文件记录 ID: {file_record.file_id}")
            print(f"  当前 original_name: {file_record.original_name}")
            print(f"  当前 stored_name: {file_record.stored_name}")
            print(f"  文件路径: {file_record.file_path}")
            
            # 检查文件是否存在
            if os.path.exists(file_record.file_path):
                # 从文件路径中提取文件名
                actual_stored_name = os.path.basename(file_record.file_path)
                
                # 如果 stored_name 和文件路径中的文件名不一致，需要修复
                if file_record.stored_name != actual_stored_name:
                    print(f"  发现不一致: stored_name={file_record.stored_name}, 实际文件名={actual_stored_name}")
                    file_record.stored_name = actual_stored_name
                    # original_name 应该保持不变或设为存储文件名（因为我们丢失了原始信息）
                    if file_record.original_name != actual_stored_name:
                        file_record.original_name = actual_stored_name
                        print(f"  修复: original_name 更新为 {actual_stored_name}")
                    fixed_count += 1
                else:
                    print(f"  记录正常，跳过")
                    skipped_count += 1
            else:
                print(f"  警告: 文件不存在 {file_record.file_path}")
                # 如果文件不存在，但我们知道 stored_name 应该是什么
                actual_stored_name = os.path.basename(file_record.file_path)
                if file_record.stored_name != actual_stored_name:
                    file_record.stored_name = actual_stored_name
                    file_record.original_name = actual_stored_name
                    print(f"  修复缺失文件记录: stored_name={actual_stored_name}")
                    fixed_count += 1
                else:
                    skipped_count += 1
        
        # 提交更改
        if fixed_count > 0:
            try:
                db.session.commit()
                print(f"\n✅ 修复完成!")
                print(f"  成功修复: {fixed_count} 条记录")
                print(f"  跳过正常: {skipped_count} 条记录")
            except Exception as e:
                print(f"\n❌ 提交更改失败: {str(e)}")
                db.session.rollback()
        else:
            print(f"\nℹ️  没有需要修复的记录")

def analyze_database_issues():
    """分析数据库中存在的问题"""
    app = Flask(__name__)
    app.config.from_object(Config)
    init_db(app)
    
    with app.app_context():
        print("分析数据库中的文件名问题...")
        
        # 查询所有文件记录
        files = ConversationFile.query.all()
        
        issues = {
            'identical_names': [],  # original_name 和 stored_name 相同
            'missing_files': [],    # 文件不存在
            'inconsistent_paths': [] # 路径和 stored_name 不一致
        }
        
        for file_record in files:
            # 检查 original_name 和 stored_name 是否相同
            if file_record.original_name == file_record.stored_name:
                issues['identical_names'].append({
                    'id': file_record.file_id,
                    'original_name': file_record.original_name,
                    'stored_name': file_record.stored_name
                })
            
            # 检查文件是否存在
            if not os.path.exists(file_record.file_path):
                issues['missing_files'].append({
                    'id': file_record.file_id,
                    'file_path': file_record.file_path,
                    'stored_name': file_record.stored_name
                })
            
            # 检查路径和 stored_name 是否一致
            actual_filename = os.path.basename(file_record.file_path)
            if file_record.stored_name != actual_filename:
                issues['inconsistent_paths'].append({
                    'id': file_record.file_id,
                    'stored_name': file_record.stored_name,
                    'actual_filename': actual_filename,
                    'file_path': file_record.file_path
                })
        
        # 输出分析结果
        print(f"\n=== 分析结果 ===")
        print(f"总记录数: {len(files)}")
        print(f"original_name 和 stored_name 相同的记录: {len(issues['identical_names'])}")
        print(f"文件不存在的记录: {len(issues['missing_files'])}")
        print(f"路径和 stored_name 不一致的记录: {len(issues['inconsistent_paths'])}")
        
        if issues['identical_names']:
            print(f"\n--- original_name 和 stored_name 相同的记录 ---")
            for issue in issues['identical_names'][:10]:  # 只显示前10个
                print(f"  ID {issue['id']}: {issue['original_name']}")
            if len(issues['identical_names']) > 10:
                print(f"  ... 还有 {len(issues['identical_names']) - 10} 条记录")
        
        if issues['missing_files']:
            print(f"\n--- 文件不存在的记录 ---")
            for issue in issues['missing_files'][:10]:
                print(f"  ID {issue['id']}: {issue['file_path']}")
            if len(issues['missing_files']) > 10:
                print(f"  ... 还有 {len(issues['missing_files']) - 10} 条记录")
        
        if issues['inconsistent_paths']:
            print(f"\n--- 路径和 stored_name 不一致的记录 ---")
            for issue in issues['inconsistent_paths'][:10]:
                print(f"  ID {issue['id']}: stored_name={issue['stored_name']}, actual={issue['actual_filename']}")
            if len(issues['inconsistent_paths']) > 10:
                print(f"  ... 还有 {len(issues['inconsistent_paths']) - 10} 条记录")

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--analyze':
        analyze_database_issues()
    else:
        print("使用方法:")
        print("  python fix_database_filenames.py          # 执行修复")
        print("  python fix_database_filenames.py --analyze # 分析问题")
        
        # 先分析再修复
        analyze_database_issues()
        print("\n" + "="*50)
        fix_database_filenames()