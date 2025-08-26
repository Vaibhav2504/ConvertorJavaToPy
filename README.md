# Code Converter Web Application

A complete Python Flask web application that converts code between Java and Python with **AI-powered conversions** and user authentication.

## Features

### Authentication System
- **User Registration**: Secure user registration with username, email, and password
- **Password Security**: Passwords are hashed using bcrypt for maximum security
- **User Login**: Authentication against MySQL database
- **Session Management**: Only logged-in users can access the converter tool
- **Input Validation**: Comprehensive form validation and error handling

### Code Conversion Tool
- **AI-Powered Conversions**: Uses OpenAI GPT-4, Anthropic Claude, or Google Gemini for intelligent code conversion
- **Fallback Custom Logic**: Advanced regex-based conversion when AI APIs are not available
- **Multiple AI Providers**: Automatic fallback between different AI services
- **Smart Conversions**: Handles complex code patterns, classes, methods, exception handling, and more
- **Real-time Conversion**: AJAX-based conversion without page refresh
- **Syntax Highlighting**: Code editor with syntax highlighting support
- **Conversion Explanations**: AI provides detailed explanations of changes made

### Technology Stack
- **Backend**: Python Flask framework
- **Database**: MySQL with mysql-connector-python
- **Frontend**: Bootstrap 5 for responsive UI
- **Security**: bcrypt for password hashing, Flask sessions
- **Architecture**: MVC pattern (Templates/Views, Flask routes/Controllers, DAO classes/Models)
- **AI Integration**: OpenAI, Anthropic, and Google AI APIs

## Installation

1. **Install Python Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure AI APIs (Optional but Recommended)**:
   - Copy `.env.example` to `.env`
   - Add your API keys for enhanced AI conversions:
     - **OpenAI**: Get from [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
     - **Anthropic**: Get from [console.anthropic.com](https://console.anthropic.com/)
     - **Google**: Get from [makersuite.google.com/app/apikey](https://makersuite.google.com/app/apikey)
   
   ```bash
   # Set environment variables
   export OPENAI_API_KEY="your_openai_key_here"
   export ANTHROPIC_API_KEY="your_anthropic_key_here"
   export GOOGLE_API_KEY="your_google_key_here"
   ```

3. **Setup MySQL Database**:
   - Install MySQL server
   - Create a database named `code_converter`
   - Update database credentials in `app.py`:
     ```python
     DB_CONFIG = {
         'host': 'localhost',
         'database': 'code_converter',
         'user': 'your_username',
         'password': 'your_password'
     }
     ```

4. **Run the Application**:
   ```bash
   python app.py
   ```

5. **Access the Application**:
   - Open your browser and go to `http://localhost:5000`

## Usage

1. **Register**: Create a new account with username, email, and password
2. **Login**: Sign in with your credentials
3. **Convert Code**: 
   - Choose between AI-powered or custom logic conversion
   - Select conversion type (Java → Python or Python → Java)
   - Paste your source code
   - Click "Convert Code" to see the result
   - View detailed explanations of the conversion
4. **View Examples**: Click the "Examples" button for sample code
5. **Configure AI**: Click "AI Config" to see available AI providers

## AI-Powered Conversion Features

### Advanced Conversions with AI
- **Context-Aware**: Understands code context and intent
- **Best Practices**: Applies language-specific best practices
- **Complex Patterns**: Handles advanced programming constructs
- **Error Handling**: Proper exception handling conversion
- **Documentation**: Adds helpful comments and explanations
- **Optimization**: Suggests improvements during conversion

### Custom Logic Fallback
### Java to Python Conversions
- Print statements: `System.out.println()` → `print()`
- Variable declarations: `int x = 5;` → `x = 5  # int`
- For loops: `for(int i=0; i<n; i++)` → `for i in range(n):`
- Method declarations: `public void method()` → `def method():`
- Exception handling: `try/catch` → `try/except`
- String operations: `.length()` → `len()`, `.charAt()` → `[]`
- Math operations: `Math.abs()` → `abs()`
- Boolean values: `true/false` → `True/False`
- Arrays: `int[] arr = new int[5];` → `arr = [0] * 5  # int array`

### Python to Java Conversions
- Print statements: `print()` → `System.out.println()`
- For loops: `for i in range(n):` → `for(int i=0; i<n; i++)`
- Function definitions: `def method():` → `public static void method()`
- Exception handling: `try/except` → `try/catch`
- String operations: `len()` → `.length()`, `[]` → `.charAt()`
- List operations: `.append()` → `.add()`
- Boolean values: `True/False` → `true/false`
- None values: `None` → `null`

## Security Features

- **Password Hashing**: All passwords are hashed using bcrypt
- **Session Management**: Secure session handling with Flask sessions
- **Input Validation**: Server-side validation for all user inputs
- **SQL Injection Prevention**: Parameterized queries to prevent SQL injection
- **Authentication Required**: Converter tool requires user authentication
- **API Key Security**: Environment variable storage for API keys

## File Structure

```
├── app.py                 # Main Flask application
├── ai_converter.py        # AI-powered conversion logic
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
├── README.md             # This file
└── templates/            # HTML templates
    ├── base.html         # Base template with common layout
    ├── index.html        # Home page
    ├── login.html        # Login form
    ├── register.html     # Registration form
    └── main.html         # Code converter interface
```

## AI Providers Comparison

| Provider | Strengths | Best For |
|----------|-----------|----------|
| **OpenAI GPT-4** | Most accurate, excellent at complex code | Production applications |
| **Anthropic Claude** | Great code understanding, detailed explanations | Learning and education |
| **Google Gemini** | Fast responses, good for simple conversions | Quick prototyping |

## Environment Variables

```bash
# Required for AI features
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key  
GOOGLE_API_KEY=your_google_api_key

# Database (update in app.py)
DB_HOST=localhost
DB_NAME=code_converter
DB_USER=root
DB_PASSWORD=your_password
```

## Database Schema

```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.