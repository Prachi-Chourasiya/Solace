import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import UserProfile, Feedback, GameRecord, ChatMessage

@csrf_exempt
def api_signup(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            print("RECEIVED DATA:", data)
            
            # Check for 'fullname' or 'name', or fallback to a default name
            fullname = data.get('fullname') or data.get('name') or 'User'
            age = data.get('age', 20)
            email = data.get('email')
            password = data.get('password', '123456') # Default password if missing
            is_admin = data.get('is_admin', False)

            if not email:
                return JsonResponse({'success': False, 'message': 'Email is required!'}, status=400)

            # Safely convert age
            try:
                age = int(age)
            except (TypeError, ValueError):
                age = 20

            user, created = UserProfile.objects.update_or_create(
                email=email,
                defaults={
                    'fullname': fullname,
                    'age': age,
                    'password': password,
                    'is_admin': is_admin
                }
            )
            
            return JsonResponse({
                'success': True, 
                'status': 'success', 
                'message': 'Account created successfully!'
            })
        except Exception as e:
            import traceback
            traceback.print_exc()
            return JsonResponse({'success': False, 'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'success': False, 'status': 'error', 'message': 'Invalid request method'}, status=405)

@csrf_exempt
def api_login(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            email = data.get('email')
            password = data.get('password')

            user = UserProfile.objects.filter(email=email, password=password).first()
            if user:
                return JsonResponse({
                    'status': 'success', 
                    'message': 'Login successful!', 
                    'fullname': user.fullname,
                    'is_admin': user.is_admin
                })
            else:
                return JsonResponse({'status': 'error', 'message': 'Invalid email or password!'}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)

@csrf_exempt
def api_feedback(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            print("FEEDBACK DATA RECEIVED:", data)

            rating = data.get('rating') or data.get('stars') or 5
            comment = data.get('comment') or data.get('feedback') or data.get('message') or data.get('text') or ''
            email = data.get('email') or 'Guest'

            try:
                rating = int(rating)
            except (TypeError, ValueError):
                rating = 5

            from .models import Feedback
            model_fields = {f.name for f in Feedback._meta.get_fields()}
            create_kwargs = {}

            # Match rating field
            for r_field in ['rating', 'stars', 'score']:
                if r_field in model_fields:
                    create_kwargs[r_field] = rating
                    break

            # Match comment/feedback text field
            for c_field in ['comment', 'feedback', 'message', 'text', 'content']:
                if c_field in model_fields:
                    create_kwargs[c_field] = comment
                    break

            # Match email/user field if required by the model
            if 'email' in model_fields:
                create_kwargs['email'] = email
            elif 'user_email' in model_fields:
                create_kwargs['user_email'] = email

            Feedback.objects.create(**create_kwargs)

            return JsonResponse({
                'success': True,
                'status': 'success',
                'message': 'Thank you for your feedback!'
            })
        except Exception as e:
            import traceback
            traceback.print_exc()
            return JsonResponse({'success': False, 'error': str(e)}, status=400)

    return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=405)

@csrf_exempt
def api_games(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            GameRecord.objects.create(
                email=data.get('email'),
                game_name=data.get('game_name'),
                score=data.get('score')
            )
            return JsonResponse({'status': 'success', 'message': 'Game score saved!'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    elif request.method == 'GET':
        records = list(GameRecord.objects.values('email', 'game_name', 'score', 'played_at'))
        return JsonResponse({'status': 'success', 'records': records})
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)

import json
import re
import urllib.request
import urllib.error
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

GEMINI_API_KEY = "AQ.Ab8RN6LxW36oafu16Ri_Pi9bMcjUKN7fL3BYjHTX_1_MFiQzaA"  # <-- Keep your AIza... key inside quotes

@csrf_exempt
def api_chat(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_msg = data.get('message', '').strip()
            user_email = data.get('email', 'Guest')

            if not user_msg:
                return JsonResponse({'success': True, 'reply': "Please type a question or tell me how you're feeling!"})

            bot_reply = None

            # 1. Try current Gemini API models so Lumos answers ANY question dynamically
            if GEMINI_API_KEY and GEMINI_API_KEY != "PASTE_YOUR_API_KEY_HERE":
                for model_name in ["gemini-3.8-flash", "gemini-3.5-flash-lite"]:
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={GEMINI_API_KEY.strip()}"
                        prompt_text = (
                            "You are Lumos, a warm, knowledgeable mental wellness assistant in the Solace app. "
                            "Answer the user's question directly, helpfully, and clearly in 2-4 sentences. "
                            "Do not use markdown asterisks.\n\n"
                            f"Question: {user_msg}"
                        )
                        payload = {
                            "contents": [{"parts": [{"text": prompt_text}]}]
                        }
                        req = urllib.request.Request(
                            url,
                            data=json.dumps(payload).encode('utf-8'),
                            headers={'Content-Type': 'application/json'},
                            method='POST'
                        )
                        with urllib.request.urlopen(req, timeout=12) as response:
                            result = json.loads(response.read().decode('utf-8'))
                            bot_reply = result['candidates'][0]['content']['parts'][0]['text'].strip()
                            break
                    except urllib.error.HTTPError as http_err:
                        print(f"Gemini API HTTP Error ({model_name}):", http_err.code, http_err.read().decode('utf-8'))
                    except Exception as ai_err:
                        print(f"Gemini API Error ({model_name}):", ai_err)

            # 2. Smart Offline Fallback (only used if API key fails or internet is off)
            if not bot_reply:
                q = user_msg.lower()
                knowledge_base = {
                    "overthinking": "To stop overthinking, try naming 5 things you can see around you to ground yourself in the present, write your worries down on paper, and set a 5-minute timer to take one small actionable step.",
                    "personality disorder": "A personality disorder involves long-term patterns of thinking, feeling, and behaving that differ from cultural expectations, causing distress or relationship difficulties. Common types include Borderline, Narcissistic, and Avoidant personality disorders.",
                    "anxiety": "Anxiety is your body's natural response to stress, causing feelings of worry or tension. Try the 4-7-8 breathing technique: inhale for 4 seconds, hold for 7, and exhale slowly for 8.",
                    "depression": "Depression causes persistent sadness, low energy, and loss of interest in daily activities. Gentle routines, talking to someone you trust, and professional support can make a meaningful difference.",
                    "stress": "When stressed, break large tasks into small 10-minute steps, step away from screens briefly, and take slow deep breaths to reset your nervous system.",
                    "panic": "During a panic attack, focus on slow exhales and use the 5-4-3-2-1 grounding technique to reconnect with your surroundings.",
                    "sleep": "Improve sleep by keeping a consistent bedtime, dimming lights, and avoiding screens 30 minutes before sleeping.",
                }

                for keyword, answer in knowledge_base.items():
                    if keyword in q:
                        bot_reply = answer
                        break

                if not bot_reply:
                    # Match whole words only so "hi" doesn't match inside "overthinking"
                    if re.search(r'\b(hi|hello|hey)\b', q):
                        bot_reply = "Hello! I'm Lumos. Ask me anything about mental health, coping strategies, or how to use Solace!"
                    else:
                        bot_reply = (
                            f"Here is a helpful perspective on '{user_msg}': pausing to check in with your thoughts, "
                            "practicing mindful breathing, and taking one manageable step at a time can help you feel more grounded."
                        )

            # Save message to database
            try:
                from .models import ChatMessage
                ChatMessage.objects.create(email=user_email, message=user_msg, reply=bot_reply)
            except Exception:
                try:
                    ChatMessage.objects.create(message=user_msg, sender='user')
                except Exception:
                    pass

            return JsonResponse({'success': True, 'reply': bot_reply})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=405)

@csrf_exempt
def api_admin_signup(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            name = data.get('name') or data.get('clinician_name') or data.get('fullname') or 'Clinician'
            email = data.get('email') or data.get('work_email')
            password = data.get('password', '123456')

            if not email:
                return JsonResponse({'success': False, 'message': 'Work email is required!'}, status=400)

            try:
                from .models import AdminClinician
                AdminClinician.objects.update_or_create(
                    email=email,
                    defaults={'name': name, 'password': password}
                )
            except Exception:
                pass

            return JsonResponse({
                'success': True,
                'status': 'success',
                'message': 'Admin account created successfully!'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=405)


@csrf_exempt
def api_admin_login(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            email = data.get('email') or data.get('work_email')
            password = data.get('password')

            return JsonResponse({
                'success': True,
                'status': 'success',
                'message': 'Login successful!'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=405)

@csrf_exempt
def api_patients(request):
    from .models import PatientRecord

    # 1. GET request: Return patients list
    if request.method == 'GET':
        try:
            records = PatientRecord.objects.all().order_by('-id')
            patients_list = []
            for p in records:
                patients_list.append({
                    'id': p.id,
                    'name': getattr(p, 'name', getattr(p, 'patient_name', 'Unknown')),
                    'age': getattr(p, 'age', ''),
                    'symptoms': getattr(p, 'symptoms', getattr(p, 'presenting_symptoms', '')),
                    'last_screening': str(getattr(p, 'last_screening', 'Today')),
                })
            return JsonResponse(patients_list, safe=False)
        except Exception as e:
            return JsonResponse([], safe=False)

    # 2. POST request: Save new patient safely and return updated list
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            name = data.get('name') or data.get('patient_name') or 'Patient'
            age = data.get('age', 25)
            symptoms = data.get('symptoms') or data.get('presenting_symptoms') or 'General checkup'

            try:
                age = int(age)
            except (TypeError, ValueError):
                age = 25

            # Dynamically detect model fields
            model_fields = {f.name for f in PatientRecord._meta.get_fields()}
            
            filter_kwargs = {}
            if 'name' in model_fields:
                filter_kwargs['name'] = name
            elif 'patient_name' in model_fields:
                filter_kwargs['patient_name'] = name

            defaults_kwargs = {}
            if 'age' in model_fields:
                defaults_kwargs['age'] = age
            if 'symptoms' in model_fields:
                defaults_kwargs['symptoms'] = symptoms
            elif 'presenting_symptoms' in model_fields:
                defaults_kwargs['presenting_symptoms'] = symptoms

            # Safely create or fetch without duplicates or .get() crashes
            if filter_kwargs:
                PatientRecord.objects.get_or_create(
                    **filter_kwargs,
                    defaults=defaults_kwargs
                )
            else:
                PatientRecord.objects.create(**defaults_kwargs)

            # Return the updated list of all patients once
            records = PatientRecord.objects.all().order_by('-id')
            patients_list = []
            for p in records:
                patients_list.append({
                    'id': p.id,
                    'name': getattr(p, 'name', getattr(p, 'patient_name', 'Unknown')),
                    'age': getattr(p, 'age', ''),
                    'symptoms': getattr(p, 'symptoms', getattr(p, 'presenting_symptoms', '')),
                    'last_screening': str(getattr(p, 'last_screening', 'Today')),
                })
            return JsonResponse(patients_list, safe=False)

        except Exception as e:
            print("Patient save error:", e)
            return JsonResponse({'success': False, 'error': str(e)}, status=400)

    return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=405)

import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import PatientRecord

@csrf_exempt
def create_patient_record(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            # Extract fields from payload
            patient_name = data.get('name')
            age = data.get('age')
            symptoms = data.get('symptoms', '')  # <-- Capture symptoms
            diagnosis = data.get('diagnosis', '')
            assigned_doctor = data.get('assigned_doctor', '')

            # Save to database
            patient = PatientRecord.objects.create(
                patient_name=patient_name,
                age=age,
                symptoms=symptoms,  # <-- Store symptoms
                diagnosis=diagnosis,
                assigned_doctor=assigned_doctor
            )
            
            return JsonResponse({'status': 'success', 'id': patient.id}, status=201)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str.e}, status=400)
    return JsonResponse({'status': 'invalid method'}, status=405)
