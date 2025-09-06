import re
import nltk
from datetime import datetime

# Try to import spaCy, fallback if not available
try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    print("SpaCy not available, using basic NLP only")

class TestCaseGenerator:
    def __init__(self):
        # Download required NLTK data
        nltk_downloads = ['punkt', 'averaged_perceptron_tagger', 'maxent_ne_chunker', 'words']
        for dataset in nltk_downloads:
            try:
                nltk.data.find(f'tokenizers/{dataset}' if dataset == 'punkt' else 
                              f'taggers/{dataset}' if 'tagger' in dataset else
                              f'chunkers/{dataset}' if 'chunker' in dataset else
                              f'corpora/{dataset}')
            except LookupError:
                try:
                    nltk.download(dataset)
                except:
                    print(f"Could not download {dataset}, continuing without it")
        
        # Load spaCy model if available
        if SPACY_AVAILABLE:
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                print("SpaCy model not found. Run: python -m spacy download en_core_web_sm")
                self.nlp = None
        else:
            self.nlp = None
        
        # Action patterns for different test scenarios
        self.action_patterns = {
            'login': ['login', 'log in', 'sign in', 'authenticate'],
            'register': ['register', 'sign up', 'create account'],
            'create': ['create', 'add', 'insert', 'make'],
            'read': ['view', 'see', 'display', 'show', 'read', 'get'],
            'update': ['update', 'edit', 'modify', 'change'],
            'delete': ['delete', 'remove', 'destroy'],
            'search': ['search', 'find', 'filter', 'look for'],
            'validate': ['validate', 'verify', 'check'],
            'submit': ['submit', 'send', 'post'],
            'navigate': ['navigate', 'go to', 'access', 'visit']
        }
        
        # Test case templates
        self.test_templates = {
            'positive': [
                "Verify that {actor} can {action} with {condition}",
                "Test successful {action} when {condition} is provided",
                "Confirm {actor} successfully performs {action}"
            ],
            'negative': [
                "Verify that {actor} cannot {action} with invalid {condition}",
                "Test {action} fails when {condition} is invalid",
                "Confirm error message appears when {actor} provides invalid {condition}"
            ],
            'boundary': [
                "Test {action} with minimum valid {condition}",
                "Test {action} with maximum valid {condition}",
                "Verify {action} fails with boundary values"
            ],
            'edge_cases': [
                "Test {action} with empty {condition}",
                "Test {action} with null {condition}",
                "Test {action} with special characters in {condition}"
            ]
        }

    def parse_requirement(self, requirement):
        """Parse requirement using improved NLP to extract key components"""
        
        # Extract components
        actors = []
        actions = []
        objects = []
        conditions = []
        
        # Simple keyword extraction
        words = requirement.lower().split()
        requirement_lower = requirement.lower()
        
        # Find actors (user, admin, customer, etc.)
        actor_keywords = ['user', 'admin', 'customer', 'visitor', 'guest', 'member', 'operator', 'system']
        for word in words:
            if word in actor_keywords:
                actors.append(word)
        
        # Find actions with better matching
        action_found = None
        for action_type, keywords in self.action_patterns.items():
            for keyword in keywords:
                if keyword in requirement_lower:
                    action_found = action_type
                    break
            if action_found:
                actions.append(action_found)
                break
        
        # Extract objects using improved heuristics
        common_objects = ['system', 'application', 'form', 'page', 'account', 'profile', 'product', 'data', 
                         'credentials', 'email', 'password', 'username', 'database', 'file', 'document']
        
        if self.nlp:
            doc = self.nlp(requirement)
            for token in doc:
                if token.pos_ in ['NOUN', 'PROPN'] and token.dep_ in ['dobj', 'pobj']:
                    objects.append(token.text.lower())
        
        # Fallback object detection
        for word in words:
            if word in common_objects and word not in objects:
                objects.append(word)
        
        # Better condition extraction
        condition_patterns = [
            r'with\s+(valid\s+)?([^,\.]+)',
            r'using\s+(valid\s+)?([^,\.]+)', 
            r'when\s+([^,\.]+)',
            r'if\s+([^,\.]+)',
            r'(valid\s+credentials)',
            r'(email\s+format)',
            r'(correct\s+password)'
        ]
        
        for pattern in condition_patterns:
            matches = re.findall(pattern, requirement_lower)
            for match in matches:
                if isinstance(match, tuple):
                    condition = ' '.join([m for m in match if m]).strip()
                else:
                    condition = match.strip()
                if condition and condition not in conditions:
                    conditions.append(condition)
        
        # Clean up extracted data
        actors = actors or ['user']
        actions = actions or ['perform action']
        
        # Better object extraction from the requirement
        if not objects:
            if 'login' in requirement_lower:
                objects = ['system']
            elif 'create' in requirement_lower or 'add' in requirement_lower:
                objects = ['item']
            elif 'search' in requirement_lower:
                objects = ['results']
            else:
                objects = ['system']
        
        if not conditions:
            if 'login' in requirement_lower:
                conditions = ['valid credentials']
            elif 'email' in requirement_lower:
                conditions = ['valid email format']
            else:
                conditions = ['valid input']
        
        return {
            'actors': actors,
            'actions': actions,
            'objects': objects,
            'conditions': conditions,
            'original': requirement
        }

    def generate_test_cases(self, requirements_text):
        """Generate test cases from requirements"""
        try:
            from nltk.tokenize import sent_tokenize
            sentences = sent_tokenize(requirements_text)
        except:
            # Fallback: simple sentence splitting
            sentences = [s.strip() for s in requirements_text.split('.') if s.strip()]
            if not sentences:
                sentences = [s.strip() for s in requirements_text.split('\n') if s.strip()]
        
        all_test_cases = []
        
        for i, sentence in enumerate(sentences):
            if len(sentence.strip()) < 10:  # Skip very short sentences
                continue
                
            parsed = self.parse_requirement(sentence)
            test_cases = self.create_test_cases(parsed, i + 1)
            all_test_cases.extend(test_cases)
        
        return {
            'total_requirements': len([s for s in sentences if len(s.strip()) >= 10]),
            'total_test_cases': len(all_test_cases),
            'test_cases': all_test_cases,
            'generated_at': datetime.now().isoformat()
        }

    def create_test_cases(self, parsed_data, req_number):
        """Create actual test cases from parsed data"""
        test_cases = []
        
        actor = parsed_data['actors'][0] if parsed_data['actors'] else 'user'
        action = parsed_data['actions'][0] if parsed_data['actions'] else 'perform action'
        obj = parsed_data['objects'][0] if parsed_data['objects'] else 'system'
        condition = parsed_data['conditions'][0] if parsed_data['conditions'] else 'valid input'
        
        # Generate different types of test cases
        test_types = ['positive', 'negative', 'boundary', 'edge_cases']
        
        for test_type in test_types:
            template = self.test_templates[test_type][0]  # Use first template for speed
            
            test_case = {
                'id': f"TC_{req_number}_{test_type}",
                'type': test_type,
                'requirement': parsed_data['original'],
                'description': template.format(
                    actor=actor,
                    action=action,
                    object=obj,
                    condition=condition
                ),
                'steps': self.generate_test_steps(action, obj, condition, test_type),
                'expected_result': self.generate_expected_result(action, obj, test_type)
            }
            
            test_cases.append(test_case)
        
        return test_cases

    def generate_test_steps(self, action, obj, condition, test_type):
        """Generate test steps based on action and type"""
        if action == 'login':
            base_steps = [
                "1. Navigate to the login page",
                f"2. Enter username and password"
            ]
        elif action == 'create':
            base_steps = [
                "1. Navigate to the creation form",
                f"2. Fill in required fields for {obj}"
            ]
        elif action == 'search':
            base_steps = [
                "1. Navigate to the search interface",
                f"2. Enter search criteria for {obj}"
            ]
        else:
            base_steps = [
                "1. Navigate to the relevant page",
                f"2. Initiate {action} for {obj}"
            ]
        
        if test_type == 'positive':
            base_steps.append(f"3. Provide {condition}")
            base_steps.append("4. Submit the form/request")
        elif test_type == 'negative':
            base_steps.append(f"3. Provide invalid {condition}")
            base_steps.append("4. Attempt to submit")
        elif test_type == 'boundary':
            base_steps.append(f"3. Use boundary values for {condition}")
            base_steps.append("4. Submit the request")
        elif test_type == 'edge_cases':
            base_steps.append(f"3. Use edge case values (empty, null, special chars)")
            base_steps.append("4. Attempt to submit")
        
        return base_steps

    def generate_expected_result(self, action, obj, test_type):
        """Generate expected results based on test type"""
        if test_type == 'positive':
            if action == 'login':
                return "User should be successfully logged in and redirected to dashboard"
            else:
                return f"The {action} operation should complete successfully"
        elif test_type == 'negative':
            return f"System should display appropriate error message and prevent {action}"
        elif test_type == 'boundary':
            return f"System should handle boundary values correctly for {action}"
        elif test_type == 'edge_cases':
            return f"System should validate input and display appropriate error messages" 