#!/usr/bin/env python3
import asyncio
import openai
import os
import json

async def test_openai():
    """Test OpenAI directly to debug the JSON response issue"""
    
    # Set up the client
    client = openai.AsyncOpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    # Test prompt
    system_prompt = "You are a file organization assistant. Analyze the provided file content and suggest an appropriate filename and folder structure."
    user_prompt = """Analyze this txt file and provide organization suggestions.

Original filename: monitoring_test.txt
File type: txt
Content preview:
This is a test file to verify file monitoring is working properly.

Please provide your response in this exact JSON format:
{
    "suggested_name": "descriptive_filename_with_extension",
    "suggested_path": "category/subcategory",
    "tags": "tag1, tag2, tag3",
    "summary": "Brief description of file content"
}

Guidelines:
- Use descriptive, professional filenames
- Create logical folder hierarchies (max 3 levels deep)
- Suggest relevant tags for searchability
- Keep summary concise (1-2 sentences)
- Use lowercase with underscores for filenames
- Common categories: documents, reports, invoices, contracts, personal, work, etc."""

    try:
        print("Testing OpenAI API call...")
        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.7,
            max_tokens=500
        )
        
        raw_response = response.choices[0].message.content
        print(f"\n=== RAW RESPONSE ===")
        print(f"Type: {type(raw_response)}")
        print(f"Repr: {repr(raw_response)}")
        print(f"Content: {raw_response}")
        
        # Try to parse it
        try:
            parsed = json.loads(raw_response.strip())
            print(f"\n=== PARSED JSON ===")
            print(json.dumps(parsed, indent=2))
        except json.JSONDecodeError as e:
            print(f"\n=== JSON PARSE ERROR ===")
            print(f"Error: {e}")
            print(f"Trying to find JSON in response...")
            
            # Try to extract JSON like the code does
            cleaned = raw_response.strip()
            json_start = cleaned.find('{')
            json_end = cleaned.rfind('}') + 1
            
            if json_start != -1 and json_end != -1:
                json_str = cleaned[json_start:json_end]
                print(f"Extracted JSON: {repr(json_str)}")
                try:
                    parsed = json.loads(json_str)
                    print("Successfully parsed extracted JSON!")
                    print(json.dumps(parsed, indent=2))
                except json.JSONDecodeError as e2:
                    print(f"Still failed to parse: {e2}")
            else:
                print("No JSON braces found")
        
    except Exception as e:
        print(f"OpenAI API Error: {e}")
        print(f"Error type: {type(e)}")

if __name__ == "__main__":
    asyncio.run(test_openai())
