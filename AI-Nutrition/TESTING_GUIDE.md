# NourishAI Voice Assistant - Complete Testing Guide

## Overview
This guide will help you test all features and conversation paths of the NourishAI Voice Assistant.

## Prerequisites

1. **Start the Backend Server**
   ```bash
   python backend_voice.py
   ```
   Wait for the message: "Uvicorn running on http://0.0.0.0:8000"

2. **Start the Frontend Dashboard**
   ```bash
   streamlit run dashboard_voice.py
   ```
   The app should open at: http://localhost:8501

3. **Browser Requirements**
   - Use Chrome, Edge, or any Chromium-based browser
   - Safari and Firefox have limited speech recognition support
   - Allow microphone permissions when prompted

---

## Testing the 4 Conversation Paths

The system automatically detects conversation modes based on keywords in your message. Here's how to test each path:

### 1. Assessment Mode (Meal Tracking)

**Purpose:** Track meals and analyze nutrition intake

**How to Trigger:**
Use keywords: "ate", "eating", "had", "meal", "breakfast", "lunch", "dinner", "food"

**Test Cases:**

#### Test 1.1: Simple Meal Reporting
**What to say/type:**
- "I had breakfast this morning"
- "I ate rice and dal for lunch"
- "I had chapati with vegetables for dinner"

**Expected Behavior:**
- Bot asks follow-up questions about portions
- Bot asks about specific food items
- Bot may ask: "What vegetables did you have?" or "How many chapatis?"
- Bot extracts meal data and shows it in expandable JSON format
- Quick reply suggestions appear like: "I had breakfast", "Tell me about my meals"

#### Test 1.2: Detailed Meal with Portions
**What to say/type:**
- "I ate 2 chapatis, dal, and mixed vegetables for lunch"
- "I had idli, sambar, and coconut chutney for breakfast"

**Expected Behavior:**
- Bot acknowledges the detailed information
- Bot provides feedback on food diversity
- Bot may suggest improvements
- Extracted data shows food groups identified

#### Test 1.3: Multiple Meals in One Day
**What to say/type:**
- "Today I had porridge for breakfast, then rice and fish curry for lunch"

**Expected Behavior:**
- Bot tracks both meals separately
- Bot calculates total food diversity
- Bot may ask about snacks or dinner

---

### 2. Advice Mode (Problem Solving)

**Purpose:** Get help with nutrition challenges and concerns

**How to Trigger:**
Use keywords: "help", "not eating", "problem", "concern", "worried"

**Test Cases:**

#### Test 2.1: Picky Eater Problem
**What to say/type:**
- "My child is not eating vegetables"
- "I'm worried my son doesn't eat fruits"
- "Help! My daughter refuses to eat anything healthy"

**Expected Behavior:**
- Bot responds with empathy
- Bot asks clarifying questions: "How old is your child?"
- Bot suggests practical solutions
- Bot may ask: "What foods does your child currently enjoy?"
- Quick replies appear like: "My child won't eat vegetables", "Need meal ideas"

#### Test 2.2: Appetite Issues
**What to say/type:**
- "I have a problem with my appetite"
- "I'm concerned I'm not eating enough"

**Expected Behavior:**
- Bot asks about recent changes in appetite
- Bot inquires about other symptoms
- Bot provides gentle advice and suggestions

#### Test 2.3: Recipe or Meal Ideas
**What to say/type:**
- "I need help planning meals"
- "Can you suggest some healthy recipes?"

**Expected Behavior:**
- Bot asks about dietary preferences
- Bot suggests Indian cuisine-based recipes
- Bot may ask about available ingredients

---

### 3. Symptom Mode (Health Concerns)

**Purpose:** Track symptoms and their relation to nutrition

**How to Trigger:**
Use keywords: "feeling", "weak", "tired", "sick", "ill", "unwell"

**Test Cases:**

#### Test 3.1: General Weakness
**What to say/type:**
- "I'm feeling weak today"
- "My child is feeling tired all the time"
- "I feel unwell"

**Expected Behavior:**
- Bot shows concern and asks about severity
- Bot asks: "When did you start feeling this way?"
- Bot inquires about recent eating patterns
- Bot may ask: "Have you eaten properly today?"
- Quick replies appear like: "Child is feeling weak", "Loss of appetite"

#### Test 3.2: Specific Symptoms
**What to say/type:**
- "I'm feeling dizzy and tired"
- "My child is sick and won't eat"

**Expected Behavior:**
- Bot asks about related symptoms
- Bot connects symptoms to nutrition
- Bot may suggest seeing a healthcare provider
- Bot tracks symptom information

#### Test 3.3: Recovery Check
**What to say/type:**
- "I'm feeling better now"
- "Everything is fine today"

**Expected Behavior:**
- Bot acknowledges improvement
- Bot may ask what helped
- Bot encourages continued healthy eating

---

### 4. Education Mode (Knowledge Sharing)

**Purpose:** Learn about nutrition concepts and food groups

**How to Trigger:**
Use general questions without the above keywords, or ask about nutrition concepts

**Test Cases:**

#### Test 4.1: Food Groups
**What to say/type:**
- "Tell me about protein"
- "What are food groups?"
- "Why is diversity important?"
- "What foods have iron?"

**Expected Behavior:**
- Bot provides educational information
- Bot uses Indian cuisine examples (dal, paneer, spinach, etc.)
- Bot explains concepts in simple terms
- Quick replies appear like: "Tell me about protein", "Why is diversity important?"

#### Test 4.2: Nutrition Guidelines
**What to say/type:**
- "How many meals should I eat per day?"
- "What is a balanced diet?"
- "How much water should I drink?"

**Expected Behavior:**
- Bot provides evidence-based guidance
- Bot personalizes advice when possible
- Bot may ask about age/activity level

#### Test 4.3: Specific Foods
**What to say/type:**
- "Is rice healthy?"
- "Tell me about the benefits of dal"
- "Should I eat eggs?"

**Expected Behavior:**
- Bot provides balanced information
- Bot explains nutritional value
- Bot suggests how to include in diet

---

## Testing Conversation Continuity

### Test: Multi-Turn Conversation
**Step 1:** Say "I had breakfast"
**Expected:** Bot asks "What did you eat?"

**Step 2:** Say "I had idli and sambar"
**Expected:** Bot acknowledges and may ask about portions or other meals

**Step 3:** Say "What are the benefits of idli?"
**Expected:** Bot switches to education mode and explains nutritional value

**Step 4:** Say "I'm feeling tired"
**Expected:** Bot switches to symptom mode and asks follow-up questions

This tests the bot's ability to:
- Switch between conversation modes
- Maintain context
- Remember beneficiary information

---

## Testing Multi-Language Support

### Test: Language Switching

1. **Start in English**
   - Authenticate with your name
   - Note the welcome message in English

2. **Switch to Hindi**
   - Use the language selector dropdown
   - Select "हिंदी (Hindi)"
   - Say or type a message
   - Expected: Bot responds in Hindi

3. **Test Other Languages**
   Try these languages:
   - Tamil (தமிழ்)
   - Telugu (తెలుగు)
   - Kannada (ಕನ್ನಡ)
   - Malayalam (മലയാളം)
   - Marathi (मराठी)
   - Bengali (বাংলা)
   - Gujarati (ગુજરાતી)
   - Punjabi (ਪੰਜਾਬੀ)
   - Odia (ଓଡ଼ିଆ)
   - Assamese (অসমীয়া)
   - Urdu (اردو)

4. **Test Speech Recognition**
   - Speak in the selected language
   - The transcript should appear in that language
   - Bot should respond in the same language

---

## Testing Voice Features

### Test 1: Voice Input

1. **Start Recording**
   - Click the microphone button 🎤
   - Button turns to ⏹️ and changes color
   - Waveform animation appears
   - Status shows "🔴 LISTENING - Speak now..."

2. **Speak Clearly**
   - Say a complete sentence
   - Watch for interim transcript (gray italic text)
   - Final transcript appears when you pause

3. **Stop Recording**
   - Click the button again OR wait for auto-stop
   - Status changes to "✅ Processing..."
   - Your message appears in the conversation

4. **Receive Response**
   - Bot processes your message (spinner shows "🤖 AI is thinking...")
   - Bot's response appears in the conversation
   - Quick reply buttons appear below bot's message

### Test 2: Voice Error Handling

1. **No Speech**
   - Click microphone and don't speak
   - Expected: "No speech detected. Try again."

2. **Timeout**
   - Speak for too long without pausing
   - Expected: Auto-stop after ~60 seconds

3. **Network Error**
   - Stop the backend server
   - Try to send a message
   - Expected: "🔌 Cannot connect to server. Please check if backend is running."

---

## Testing Text Input

### Test 1: Text Message

1. **Find the Text Section**
   - Scroll down to "⌨️ Type your message"
   - Note: The old "Or type your message instead" expander has been removed

2. **Type a Message**
   - Enter text in the text area
   - Click "📤 Send Text Message"

3. **Verify Processing**
   - Spinner appears: "🤖 AI is thinking..."
   - Message appears in conversation history
   - Bot responds

### Test 2: Text Error Handling

1. **Empty Message**
   - Click send without typing
   - Expected: "Please type a message first"

2. **Long Text**
   - Type a very long message (500+ words)
   - Expected: Bot should still process it

---

## Testing Quick Reply Suggestions

### Test: Click Quick Replies

1. **After Bot Response**
   - Look for quick reply buttons
   - They appear below bot messages

2. **Click a Suggestion**
   - Example: Click "I had breakfast"
   - Expected: Message is sent automatically
   - Bot responds

3. **Mode-Specific Suggestions**
   - **Assessment Mode:** "I had breakfast", "Tell me about my meals"
   - **Advice Mode:** "My child won't eat vegetables", "Need meal ideas"
   - **Symptom Mode:** "Child is feeling weak", "Loss of appetite"
   - **Education Mode:** "Tell me about protein", "Why is diversity important?"

---

## Testing Beneficiary Profiles

### Test 1: New User

1. **Enter a New Name**
   - Sidebar: Enter "TestUser123"
   - Click "🚀 Start Conversation"

2. **Check Welcome Message**
   - Expected: "Hello! Nice to meet you! I'm NourishAI..."
   - Bot asks what you ate for your last meal
   - Bot offers to answer nutrition questions

3. **Verify Profile**
   - Sidebar shows ✅ TestUser123
   - Beneficiary data shows N/A for most fields

### Test 2: Existing User

1. **Enter Existing Name**
   - Try names from the sample data: "Priya", "Aarav", "Ananya"
   - Click "🚀 Start Conversation"

2. **Check Personalized Welcome**
   - Expected: "Welcome back [Name]! Great to see you again!"
   - Bot mentions your age group and region
   - Bot mentions your risk level
   - Bot asks if you've eaten today

3. **Verify Profile Data**
   - Sidebar shows:
     - Age group
     - Region
     - Risk category and score
     - Meals per day
     - Food diversity score

### Test 3: Profile Actions

1. **New Conversation**
   - Click "🔄 New Conversation"
   - Expected: Message history clears
   - Welcome message remains
   - New conversation ID generated

2. **Logout**
   - Click "🚪 Logout"
   - Expected: Returns to login screen
   - All data cleared
   - Must re-authenticate

---

## Testing Data Extraction

### Test: Meal Data Extraction

1. **Report a Detailed Meal**
   - Say: "I ate 2 chapatis, dal, rice, mixed vegetables, and curd for lunch"

2. **Check Bot Response**
   - Bot should acknowledge all food items
   - Bot may provide feedback on diversity

3. **View Extracted Data**
   - Look for "📊 View extracted meal data" expandable section
   - Click to expand
   - Verify JSON contains:
     ```json
     {
       "meal_type": "lunch",
       "foods": ["chapati", "dal", "rice", "vegetables", "curd"],
       "food_groups": ["grains", "protein", "vegetables", "dairy"],
       "diversity_score": 4
     }
     ```

---

## Testing Edge Cases

### Test 1: Rapid Messages
- Send multiple messages quickly
- Expected: All messages should be processed in order

### Test 2: Very Long Conversation
- Have a conversation with 20+ messages
- Scroll through history
- Expected: All messages display correctly

### Test 3: Special Characters
- Type messages with emojis: "I ate 🍚 rice and 🥘 curry"
- Expected: Bot processes normally

### Test 4: Mixed Languages
- Switch languages mid-conversation
- Expected: Bot responds in new language
- History retains old language messages

### Test 5: Simultaneous Voice and Text
- Start voice recording
- Quickly click text send
- Expected: One should complete before the other starts

---

## Performance Testing

### Test 1: Response Time
- Normal message should respond within 3-5 seconds
- If longer than 30 seconds, timeout error appears

### Test 2: API Status
- Check the status indicators at the top:
  - Gemini AI: 🟢 Active
  - Voice Output: 🟢 Active
  - Voice Input: 🟢 Active

- If any are 🔴 Inactive:
  - Check Google API credentials
  - Check internet connection
  - Restart backend server

---

## Common Issues & Troubleshooting

### Issue 1: "Processing..." Never Ends
**Fixed!** Now shows timeout error after 30 seconds

**If still occurs:**
- Check backend logs for errors
- Restart backend server
- Check Google API quota

### Issue 2: Voice Not Working
**Possible causes:**
- Browser doesn't support speech recognition (use Chrome/Edge)
- Microphone permissions denied
- No microphone connected

**Solution:**
- Grant microphone permissions
- Check browser console for errors
- Try text input instead

### Issue 3: Wrong Language Response
**Check:**
- Language selector shows correct language
- Speech recognition language matches
- Backend translation is working

### Issue 4: Extracted Data Not Showing
**Check:**
- Bot response contains structured data
- Look for expandable "📊 View extracted meal data"
- Not all messages have extracted data (only meal reports)

### Issue 5: Quick Replies Not Appearing
**Check:**
- Bot has sent suggestions in response
- Not all responses have suggestions
- Suggestions are mode-specific

---

## Feature Checklist

Use this checklist to ensure all features work:

- [ ] Voice recording starts/stops
- [ ] Speech recognition transcribes correctly
- [ ] Text input sends messages
- [ ] Bot responds to messages
- [ ] Error messages display when appropriate
- [ ] Timeout handling works (30 seconds)
- [ ] Assessment mode detects meal tracking
- [ ] Advice mode detects problems/help requests
- [ ] Symptom mode detects health concerns
- [ ] Education mode provides information
- [ ] Language switching works
- [ ] Multi-language speech recognition
- [ ] Quick reply buttons work
- [ ] Extracted meal data displays
- [ ] New user welcome message
- [ ] Existing user personalized welcome
- [ ] Conversation history displays
- [ ] New conversation button works
- [ ] Logout button works
- [ ] API status indicators show correct status
- [ ] Profile data displays in sidebar

---

## Sample Test Conversations

### Sample 1: Complete Meal Tracking Session
```
User: "Good morning!"
Bot: "Good morning! Have you had breakfast yet?"
User: "Yes, I had idli"
Bot: "Great! How many idlis did you have? And did you have anything with them?"
User: "3 idlis with sambar and coconut chutney"
Bot: "Wonderful! That's a nutritious South Indian breakfast. The idlis provide carbohydrates,
      sambar has protein from lentils, and coconut has healthy fats. Would you like to track
      lunch and dinner as well?"
User: "Yes, I'll tell you after I eat lunch"
Bot: "Perfect! I'll be here whenever you're ready."
```

### Sample 2: Problem-Solving Session
```
User: "I need help"
Bot: "Of course! I'm here to help. What would you like assistance with?"
User: "My daughter doesn't eat vegetables"
Bot: "I understand your concern. How old is your daughter?"
User: "She's 5 years old"
Bot: "At 5 years old, children can be particular about food. Here are some strategies:
      1. Mix vegetables into foods she likes (add spinach to parathas)
      2. Make vegetables fun (vegetable faces on rice)
      3. Let her help with cooking
      Have you tried any of these approaches?"
```

### Sample 3: Educational Session
```
User: "What are food groups?"
Bot: "Great question! Food groups are categories of foods with similar nutritional properties.
      The main groups are:
      1. Grains (rice, chapati, bread)
      2. Proteins (dal, paneer, eggs, fish)
      3. Vegetables (spinach, carrots, beans)
      4. Fruits (banana, apple, mango)
      5. Dairy (milk, curd, buttermilk)
      6. Fats (oil, ghee, nuts)

      Eating from all groups ensures balanced nutrition. Which group would you like to know more about?"
```

---

## Next Steps

After testing:
1. Note any bugs or issues
2. Check backend logs for errors
3. Verify data is saved in conversation_logs.csv
4. Test with real users for feedback
5. Monitor API usage and costs

---

## Questions or Issues?

If you encounter any problems during testing:
1. Check the backend terminal for error logs
2. Check the browser console (F12) for JavaScript errors
3. Verify all dependencies are installed
4. Ensure Google API credentials are valid
5. Check that ports 8000 and 8501 are not blocked

---

**Happy Testing! 🎉**
