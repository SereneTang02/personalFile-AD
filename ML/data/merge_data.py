"""
合并 LLM 生成和本地代码生成的训练数据
"""

import pandas as pd
import os

print("=" * 60)
print("合并训练数据")
print("=" * 60)
print()

# 读取 LLM 生成的数据
llm_file = "trainData/train_data_llm_500.csv"
local_file = "trainData/train_data_local_1500.csv"

print(f"读取 LLM 生成的数据: {llm_file}")
df_llm = pd.read_csv(llm_file)
print(f"  - 样本数: {len(df_llm)}")
print(f"  - Viewed: {df_llm['viewed'].sum()} ({df_llm['viewed'].mean():.2%})")
print(f"  - Clicked: {df_llm['clicked'].sum()} ({df_llm['clicked'].mean():.2%})")
print(f"  - Purchased: {df_llm['purchased'].sum()} ({df_llm['purchased'].mean():.2%})")
print()

print(f"读取本地生成的数据: {local_file}")
df_local = pd.read_csv(local_file)
print(f"  - 样本数: {len(df_local)}")
print(f"  - Viewed: {df_local['viewed'].sum()} ({df_local['viewed'].mean():.2%})")
print(f"  - Clicked: {df_local['clicked'].sum()} ({df_local['clicked'].mean():.2%})")
print(f"  - Purchased: {df_local['purchased'].sum()} ({df_local['purchased'].mean():.2%})")
print()

# 合并数据
print("合并数据...")
df_combined = pd.concat([df_llm, df_local], ignore_index=True)
print(f"合并后样本数: {len(df_combined)}")
print()

# 统计合并后的标签分布
print("=" * 60)
print("合并后的数据统计")
print("=" * 60)
print(f"总样本数: {len(df_combined)}")
print(f"Viewed: {df_combined['viewed'].sum()} ({df_combined['viewed'].mean():.2%})")
print(f"Clicked: {df_combined['clicked'].sum()} ({df_combined['clicked'].mean():.2%})")
print(f"Purchased: {df_combined['purchased'].sum()} ({df_combined['purchased'].mean():.2%})")
print(f"Page Context: Home={len(df_combined[df_combined['page_context']=='home'])}, Search={len(df_combined[df_combined['page_context']=='search'])}")
print()

# 保存合并后的数据
output_file = "trainData/train_data_combined_2000.csv"
df_combined.to_csv(output_file, index=False)
print(f"[OK] 合并数据已保存: {output_file}")
print()

# 数据预览
print("数据预览:")
print(df_combined.head(10))
print()

# 详细统计
print("=" * 60)
print("详细统计信息")
print("=" * 60)
print(df_combined.describe())
print()

print("=" * 60)
print("[成功] 数据合并完成！")
print("=" * 60)
print(f"最终文件: {output_file}")
print(f"总样本数: {len(df_combined)}")
print()

# 数据来源统计
print("数据来源:")
print(f"  - LLM 生成 (GPT-4o): {len(df_llm)} 条 ({len(df_llm)/len(df_combined):.1%})")
print(f"  - 本地代码生成: {len(df_local)} 条 ({len(df_local)/len(df_combined):.1%})")
