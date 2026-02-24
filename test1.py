import os
import json
from dotenv import load_dotenv
from openai import OpenAI
 
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
 
 
# ---------------- STEP 1: Generate Clarification Questions ---------------- #
 
def generate_questions(requirement_text):
    prompt = f"""
You are a senior product analyst.
 
Analyze this raw requirement carefully:
 
"{requirement_text}"
 
Generate structured clarification questions in these categories:
 
1. Functional
2. Non-functional (performance, SLA)
3. Security
4. Edge cases & failure handling
5. Platform compatibility
6. Rate limiting & abuse prevention
7. Compliance & logging
8. UX details
 
Rules:
- Ask at least 12 questions.
- Be specific and measurable.
- Do NOT generate user stories yet.
- Return valid JSON only.
 
Format:
{{
  "questions": [
    {{
      "category": "Functional",
      "question": "..."
    }}
  ]
}}
"""
 
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )
 
    return json.loads(response.choices[0].message.content)
 
 
# ---------------- STEP 2: Generate Final Structured Stories ---------------- #
 
def generate_final_output(requirement_text, answers):
    prompt = f"""
You are a senior agile product expert.
 
Original Requirement:
{requirement_text}
 
Stakeholder Clarifications:
{answers}
 
Now generate:
 
1. Atomic user stories
2. Measurable acceptance criteria (Given/When/Then)
3. Structured edge cases grouped into:
   - invalid_input
   - timeout_delay
   - concurrency
   - failure_scenarios
   - security_risks
   - rate_limiting
   - platform_compatibility
4. Any remaining ambiguities
 
Return valid JSON only:
 
{{
  "user_stories": [
    {{
      "story": "As a...",
      "acceptance_criteria": [],
      "edge_cases": {{}},
      "remaining_ambiguities": []
    }}
  ]
}}
"""
 
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )
 
    return json.loads(response.choices[0].message.content)
 
 
# ---------------- INTERACTIVE FLOW ---------------- #
 
def main():
    print("\n🚀 GenAI Agile Requirement Clarifier Bot")
    print("Paste your raw requirement below:\n")
 
    requirement = input("Requirement: ")
 
    print("\n🔍 Analyzing requirement...\n")
 
    questions_data = generate_questions(requirement)
 
    answers = {}
 
    print("\n📝 Please answer the following clarification questions:\n")
 
    for i, q in enumerate(questions_data["questions"], start=1):
        print(f"{i}. [{q['category']}] {q['question']}")
        user_answer = input("Your answer: ")
        answers[q["question"]] = user_answer
        print()
 
    print("\n⚙️ Generating structured user stories...\n")
 
    final_output = generate_final_output(
        requirement,
        json.dumps(answers, indent=2)
    )
 
    print("\n✅ Final Structured Output:\n")
    print(json.dumps(final_output, indent=2))
 
 
if __name__ == "__main__":
    main()
