"""
Test script for Voice Tech for All API Specification
"""
import requests
import wave
import numpy as np
from pathlib import Path

# Create a dummy test WAV file if it doesn't exist
test_wav_path = 'test_speaker.wav'
if not Path(test_wav_path).exists():
    print(f"Creating test WAV file: {test_wav_path}")
    sample_rate = 22050
    duration = 2.0  # 2 seconds
    audio_data = np.random.randint(-32768, 32767, int(sample_rate * duration), dtype=np.int16)

    with wave.open(test_wav_path, 'wb') as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(audio_data.tobytes())
    print(f"Test WAV file created successfully")

# Define the base URL of the API
base_url = 'http://localhost:7860/Get_Inference'

# Test cases for different languages
test_cases = [
    {
        'text': 'this is a test sentence for english language.',
        'lang': 'english',
        'output': 'output_english.wav'
    },
    {
        'text': 'નમસ્તે આ એક પરીક્ષણ વાક્ય છે.',
        'lang': 'gujarati',
        'output': 'output_gujarati.wav'
    },
    {
        'text': 'ಮಾದರಿಯು ಸರಿಯಾಗಿ ಕಾರ್ಯ ನಿರ್ವ ಹಿಸುತ್ತಿದೆಯೇ ಎಂದು ಖಚಿತಪಡಿಸಿಕೊ ಳ್ಳಲು ಬಳಸಲಾಗುವ ಪರೀ ಕ್ಷಾ ವಾಕ್ಯ ಇದು.',
        'lang': 'kannada',
        'output': 'output_kannada.wav'
    }
]

print(f"\n{'='*60}")
print(f"Testing Voice Tech for All API")
print(f"API Endpoint: {base_url}")
print(f"{'='*60}\n")

for i, test_case in enumerate(test_cases, 1):
    print(f"Test {i}/{len(test_cases)}: {test_case['lang']}")
    print(f"  Text: {test_case['text'][:50]}...")

    # Set up the query parameters
    params = {
        'text': test_case['text'],
        'lang': test_case['lang'],
    }

    try:
        # Send the GET request with file
        with open(test_wav_path, "rb") as audio_file:
            files = {'speaker_wav': audio_file}
            response = requests.get(base_url, params=params, files=files)

        # Check if the request was successful
        if response.status_code == 200:
            # Save the audio content to a file
            output_path = test_case['output']
            with open(output_path, 'wb') as f:
                f.write(response.content)
            print(f"  Status: SUCCESS (200)")
            print(f"  Output saved: {output_path}")
            print(f"  File size: {len(response.content)} bytes")
        else:
            print(f"  Status: FAILED ({response.status_code})")
            print(f"  Response: {response.text}")

    except Exception as e:
        print(f"  Status: ERROR")
        print(f"  Error: {str(e)}")

    print()

print(f"{'='*60}")
print(f"Testing complete!")
print(f"{'='*60}")
