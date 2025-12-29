import pandas as pd
import random
from ast import literal_eval

# 시드 값 고정
SEED = 42
random.seed(SEED)

# 데이터 load
df = pd.read_csv('train.csv')

# Flatten the JSON df
records = []
for _, row in df.iterrows():
    problems = literal_eval(row['problems'])
    
    # Extract original data
    choices = problems['choices']
    answer = problems.get('answer', None)
    
    # If answer exists, convert to 5 choices and randomize
    if answer is not None:
        # Ensure we have the correct number of choices
        num_choices = len(choices)
        
        if num_choices == 4:
            # Add a dummy choice for 4-choice questions
            choices = choices + ["해당 없음"]  # or any other appropriate dummy text
        
        # Create index mapping with seed based on row id for consistency
        # Use row id to ensure same question always gets same shuffle
        row_seed = hash(row['id']) % (2**32)
        local_random = random.Random(row_seed)

        # Create index mapping: original positions to new positions
        indices = list(range(5))
        random.shuffle(indices)
        
        # Rearrange choices according to shuffled indices
        new_choices = [choices[i] if i < len(choices) else choices[-1] for i in indices]
        
        # Find new answer position (where the original answer moved to)
        # answer is 1-indexed, so we need to adjust
        original_answer_idx = answer - 1  # Convert to 0-indexed
        new_answer = indices.index(original_answer_idx) + 1  # Convert back to 1-indexed
        
        choices = new_choices
        answer = new_answer
    
    record = {
        'id': row['id'],
        'paragraph': row['paragraph'],
        'question': problems['question'],
        'choices': choices,
        'answer': answer,
        'question_plus': problems.get('question_plus', None)
    }
    
    records.append(record)
        
# Convert to DataFrame
df = pd.DataFrame(records)

# Verify the distribution
print("Answer distribution:")
print(df['answer'].value_counts().sort_index())
print(f"\nTotal records: {len(df)}")

# Save to CSV
output_filename = 'shuffled_dataset.csv'
df.to_csv(output_filename, index=False, encoding='utf-8-sig')
print(f"\nDataset saved to '{output_filename}'")