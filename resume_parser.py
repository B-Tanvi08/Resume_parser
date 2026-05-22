import re
import spacy
import docx2txt
import PyPDF2
import os
from typing import Dict, List, Optional

# Load spaCy model for NLP processing
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Please install the English language model: python -m spacy download en_core_web_sm")
    nlp = None

# Common patterns for extraction
EMAIL_PATTERN = re.compile(r"[\w\.-]+@[\w\.-]+\.\w+")
PHONE_PATTERN = re.compile(r"\+?\d[\d\s\-\(\)]{8,15}")
EDUCATION_KEYWORDS = ["bachelor", "master", "phd", "b.tech", "m.tech", "b.sc", "m.sc", "mba", 
                      "bachelor's", "master's", "doctorate", "diploma", "certificate"]
SKILLS = ['python', 'java', 'javascript', 'html', 'css', 'react', 'angular', 'vue', 'node.js',
          'excel', 'powerpoint', 'word', 'sql', 'mysql', 'postgresql', 'mongodb',
          'c++', 'c#', '.net', 'php', 'ruby', 'go', 'rust', 'swift', 'kotlin',
          'data analysis', 'machine learning', 'deep learning', 'tensorflow', 'pytorch',
          'scikit-learn', 'pandas', 'numpy', 'matplotlib', 'seaborn', 'docker', 'kubernetes',
          'aws', 'azure', 'gcp', 'git', 'github', 'agile', 'scrum', 'jira']

class ResumeParser:
    def __init__(self):
        self.nlp = nlp
        if not self.nlp:
            raise ValueError("spaCy model not loaded. Please install: python -m spacy download en_core_web_sm")
    
    def extract_text_from_pdf(self, path: str) -> str:
        """Extract text from PDF file"""
        try:
            with open(path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error reading PDF file: {e}")
            return ""

    def extract_text_from_docx(self, path: str) -> str:
        """Extract text from DOCX file"""
        try:
            return docx2txt.process(path)
        except Exception as e:
            print(f"Error reading DOCX file: {e}")
            return ""

    def extract_basic_info(self, text: str) -> Dict[str, List[str]]:
        """Extract basic information like email, phone, and name"""
        info = {
            "email": [],
            "phone": [],
            "name": []
        }
        
        # Extract emails
        emails = EMAIL_PATTERN.findall(text)
        info["email"] = list(set(emails))
        
        # Extract phone numbers
        phones = PHONE_PATTERN.findall(text)
        info["phone"] = list(set(phones))
        
        # Extract names using spaCy NER
        doc = self.nlp(text)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                info["name"].append(ent.text)
        
        # Remove duplicates
        info["name"] = list(set(info["name"]))
        
        return info

    def extract_education(self, text: str) -> List[str]:
        """Extract education information"""
        education_info = []
        lines = text.lower().split('\n')
        
        for line in lines:
            line = line.strip()
            if any(keyword in line for keyword in EDUCATION_KEYWORDS):
                education_info.append(line)
        
        return list(set(education_info))

    def extract_skills(self, text: str) -> List[str]:
        """Extract skills from text"""
        found_skills = []
        text_lower = text.lower()
        
        for skill in SKILLS:
            if skill in text_lower:
                found_skills.append(skill)
        
        return list(set(found_skills))

    def extract_experience(self, text: str) -> List[str]:
        """Extract work experience information"""
        experience_info = []
        lines = text.split('\n')
        
        # Look for experience-related keywords
        experience_keywords = ['experience', 'work', 'employment', 'job', 'position', 'role']
        
        for i, line in enumerate(lines):
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in experience_keywords):
                # Get the next few lines as experience details
                experience_text = line
                for j in range(i+1, min(i+5, len(lines))):
                    if lines[j].strip():
                        experience_text += "\n" + lines[j]
                experience_info.append(experience_text.strip())
        
        return experience_info

    def parse_resume(self, file_path: str) -> Dict[str, any]:
        """Main function to parse resume and extract all information"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Determine file type and extract text
        if file_path.lower().endswith('.pdf'):
            text = self.extract_text_from_pdf(file_path)
        elif file_path.lower().endswith('.docx'):
            text = self.extract_text_from_docx(file_path)
        else:
            raise ValueError("Unsupported file format. Please use PDF or DOCX files.")
        
        if not text.strip():
            raise ValueError("No text could be extracted from the file.")
        
        # Extract all information
        result = self.extract_basic_info(text)
        result['education'] = self.extract_education(text)
        result['skills'] = self.extract_skills(text)
        result['experience'] = self.extract_experience(text)
        result['raw_text'] = text[:500] + "..." if len(text) > 500 else text  # First 500 chars
        
        return result

def main():
    """Example usage of the ResumeParser"""
    parser = ResumeParser()
    
    # Example usage - you would replace this with your actual file path
    try:
        # This is an example - you need to provide an actual resume file
        print("Resume Parser - Medium Complexity")
        print("=" * 40)
        print("To use this parser:")
        print("1. Place your resume (PDF or DOCX) in the same directory")
        print("2. Update the file_path variable below")
        print("3. Run the script")
        
       # actual file path
        result = parser.parse_resume(r"E:\Clg-PDF\student\INTERNSHIP\resume_parser\datasets\resume-sample.docx")
        print("\nExtracted Information:")
        for key, value in result.items():
            if key != 'raw_text':
                print(f"\n{key.upper()}:")
                if isinstance(value, list):
                    for item in value:
                        print(f"  - {item}")
                else:
                    print(f"  {value}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main() 