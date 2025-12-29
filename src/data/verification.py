import pandas as pd
from ast import literal_eval

# Load original and shuffled datasets
original_df = pd.read_csv('train.csv')
shuffled_df = pd.read_csv('shuffled_dataset.csv')

# Function to get the actual answer text from choices
def get_answer_text(choices, answer_idx):
    """Get the answer text from choices list using 1-indexed answer"""
    if isinstance(choices, str):
        choices = literal_eval(choices)
    if answer_idx is None or pd.isna(answer_idx):
        return None
    return choices[int(answer_idx) - 1]  # Convert to 0-indexed

# Verify that answers match
verification_results = []
mismatches = []

for idx, orig_row in original_df.iterrows():
    # Get original data
    orig_problems = literal_eval(orig_row['problems'])
    orig_choices = orig_problems['choices']
    orig_answer_idx = orig_problems.get('answer', None)
    orig_answer_text = get_answer_text(orig_choices, orig_answer_idx) if orig_answer_idx else None
    
    # Get shuffled data
    shuf_row = shuffled_df[shuffled_df['id'] == orig_row['id']].iloc[0]
    shuf_choices = literal_eval(shuf_row['choices']) if isinstance(shuf_row['choices'], str) else shuf_row['choices']
    shuf_answer_idx = shuf_row['answer']
    shuf_answer_text = get_answer_text(shuf_choices, shuf_answer_idx) if shuf_answer_idx else None
    
    # Compare
    match = (orig_answer_text == shuf_answer_text)
    
    verification_results.append({
        'id': orig_row['id'],
        'original_answer_idx': orig_answer_idx,
        'shuffled_answer_idx': shuf_answer_idx,
        'original_answer_text': orig_answer_text,
        'shuffled_answer_text': shuf_answer_text,
        'match': match
    })
    
    if not match:
        mismatches.append({
            'id': orig_row['id'],
            'original_choices': orig_choices,
            'shuffled_choices': shuf_choices,
            'original_answer': f"{orig_answer_idx}: {orig_answer_text}",
            'shuffled_answer': f"{shuf_answer_idx}: {shuf_answer_text}"
        })

# Create verification DataFrame
verify_df = pd.DataFrame(verification_results)

# Print summary
print("=" * 80)
print("VERIFICATION SUMMARY")
print("=" * 80)
print(f"Total records: {len(verify_df)}")
print(f"Matching answers: {verify_df['match'].sum()}")
print(f"Mismatching answers: {(~verify_df['match']).sum()}")
print(f"Match rate: {verify_df['match'].mean() * 100:.2f}%")

# Show answer distribution comparison
print("\n" + "=" * 80)
print("ANSWER DISTRIBUTION COMPARISON")
print("=" * 80)
print("\nOriginal distribution:")
orig_answers = [literal_eval(row['problems'])['answer'] for _, row in original_df.iterrows() 
                if literal_eval(row['problems']).get('answer') is not None]
print(pd.Series(orig_answers).value_counts().sort_index())

print("\nShuffled distribution:")
print(shuffled_df['answer'].value_counts().sort_index())

# Show sample comparisons
print("\n" + "=" * 80)
print("SAMPLE COMPARISONS (First 5 records)")
print("=" * 80)
for i in range(min(5, len(verify_df))):
    row = verify_df.iloc[i]
    print(f"\nID: {row['id']}")
    print(f"  Original: Answer {row['original_answer_idx']} → '{row['original_answer_text']}'")
    print(f"  Shuffled: Answer {row['shuffled_answer_idx']} → '{row['shuffled_answer_text']}'")
    print(f"  Match: {'✓' if row['match'] else '✗'}")

# If there are mismatches, show them
if mismatches:
    print("\n" + "=" * 80)
    print(f"MISMATCHES FOUND ({len(mismatches)} records)")
    print("=" * 80)
    for mismatch in mismatches[:3]:  # Show first 3 mismatches
        print(f"\nID: {mismatch['id']}")
        print(f"  Original choices: {mismatch['original_choices']}")
        print(f"  Shuffled choices: {mismatch['shuffled_choices']}")
        print(f"  Original answer: {mismatch['original_answer']}")
        print(f"  Shuffled answer: {mismatch['shuffled_answer']}")

# Save verification results
verify_df.to_csv('verification_results.csv', index=False, encoding='utf-8-sig')
print(f"\n\nDetailed verification results saved to 'verification_results.csv'")