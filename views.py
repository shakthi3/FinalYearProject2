from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView, PasswordResetView, PasswordChangeView
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.views import View
from django.contrib.auth.decorators import login_required 
from django.contrib.auth import logout as auth_logout
import numpy as np
import joblib
from .forms import RegisterForm, LoginForm, UpdateUserForm, UpdateProfileForm




def home(request):
    return render(request, 'users/home.html')

@login_required(login_url='users-register')


def index(request):
    return render(request, 'app/index.html')

class RegisterView(View):
    form_class = RegisterForm
    initial = {'key': 'value'}
    template_name = 'users/register.html'

    def dispatch(self, request, *args, **kwargs):
        # will redirect to the home page if a user tries to access the register page while logged in
        if request.user.is_authenticated:
            return redirect(to='/')

        # else process dispatch as it otherwise normally would
        return super(RegisterView, self).dispatch(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        form = self.form_class(initial=self.initial)
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST)

        if form.is_valid():
            form.save()

            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}')

            return redirect(to='login')

        return render(request, self.template_name, {'form': form})


# Class based view that extends from the built in login view to add a remember me functionality

class CustomLoginView(LoginView):
    form_class = LoginForm

    def form_valid(self, form):
        remember_me = form.cleaned_data.get('remember_me')

        if not remember_me:
            # set session expiry to 0 seconds. So it will automatically close the session after the browser is closed.
            self.request.session.set_expiry(0)

            # Set session as modified to force data updates/cookie to be saved.
            self.request.session.modified = True

        # else browser session will be as long as the session cookie time "SESSION_COOKIE_AGE" defined in settings.py
        return super(CustomLoginView, self).form_valid(form)


class ResetPasswordView(SuccessMessageMixin, PasswordResetView):
    template_name = 'users/password_reset.html'
    email_template_name = 'users/password_reset_email.html'
    subject_template_name = 'users/password_reset_subject'
    success_message = "We've emailed you instructions for setting your password, " \
                      "if an account exists with the email you entered. You should receive them shortly." \
                      " If you don't receive an email, " \
                      "please make sure you've entered the address you registered with, and check your spam folder."
    success_url = reverse_lazy('users-home')


class ChangePasswordView(SuccessMessageMixin, PasswordChangeView):
    template_name = 'users/change_password.html'
    success_message = "Successfully Changed Your Password"
    success_url = reverse_lazy('users-home')


@login_required
def profile(request):
    if request.method == 'POST':
        user_form = UpdateUserForm(request.POST, instance=request.user)
        profile_form = UpdateProfileForm(request.POST, request.FILES, instance=request.user.profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile is updated successfully')
            return redirect(to='users-profile')
    else:
        user_form = UpdateUserForm(instance=request.user)
        profile_form = UpdateProfileForm(instance=request.user.profile)

    return render(request, 'users/profile.html', {'user_form': user_form, 'profile_form': profile_form})







from django.shortcuts import render
from django.http import JsonResponse
# import random
# import json
import numpy as np
# from nltk.tokenize import word_tokenize
# from nltk.stem import WordNetLemmatizer
#from .models import Response, models
from Chatbot.processor import chatbot_response
# Remove the comments to download additional nltk packages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

@require_POST
@csrf_exempt
def chatbot_response_view(request):
    if request.method == 'POST':
        the_question = request.POST.get('question', '')

        response = chatbot_response(the_question)
        print(response)

        return JsonResponse({"response": response})
    else:
        
        return JsonResponse({"message": "This endpoint only accepts POST requests."})
 



def logout_view(request):  
    auth_logout(request)
    return redirect('/')


from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import requests
import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import requests
import json

# ===============================
# GEOCODE USING OSM NOMINATIM
# ===============================
def geocode_place(place_name):
    if not place_name or len(place_name.strip()) < 2:
        return None

    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": place_name.strip(),
        "format": "json",
        "limit": 1,
        "addressdetails": 1
    }
    headers = {"User-Agent": "EntertainmentFinder/1.0 (Chennai, India)"}

    try:
        r = requests.get(url, params=params, headers=headers, timeout=10)
        r.raise_for_status()
        data = r.json()
        if data and len(data) > 0:
            return {
                "lat": float(data[0]["lat"]),
                "lon": float(data[0]["lon"]),
            }
    except Exception as e:
        print(f"Geocoding Error '{place_name}': {e}")
    return None


def entertainment_finder(request):
    return render(request, "app/entertainment_finder.html")

@csrf_exempt
def search_places(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request"}, status=400)

    area = request.POST.get("area", "").strip()
    place_type = request.POST.get("type", "").strip()
    user_location = request.POST.get("user_location", "").strip()

    if not area or not place_type or not user_location:
        return JsonResponse({"error": "Missing fields"}, status=400)

    area_coord = geocode_place(area)
    user_coord = geocode_place(user_location)

    if not area_coord:
        return JsonResponse({"error": f"Could not find area: {area}"}, status=404)
    if not user_coord:
        return JsonResponse({"error": f"Could not find your location: {user_location}"}, status=404)

    # OSM Tag Mapping
    osm_tags = {
        "mall": '["shop"="mall"]',
        "park": '["leisure"="park"]',
        "beach": '["natural"="beach"]',
        "cinema": '["amenity"="cinema"]',
        "museum": '["tourism"="museum"]',
        "cafe": '["amenity"="cafe"]',
        "restaurant": '["amenity"="restaurant"]',
        "temple": '["amenity"="place_of_worship"]',
        "arcade": '["leisure"="arcade"]',
    }

    tag_filter = osm_tags.get(place_type.lower(), f'["amenity"="{place_type.lower()}"]')

    # Clean query - remove extra newlines and spaces
    query = f"""
[out:json][timeout:30];
(
  node{tag_filter}(around:5000,{area_coord["lat"]},{area_coord["lon"]});
  way{tag_filter}(around:5000,{area_coord["lat"]},{area_coord["lon"]});
  relation{tag_filter}(around:5000,{area_coord["lat"]},{area_coord["lon"]});
);
out center tags;
""".strip()

    try:
        # IMPORTANT: Use POST instead of GET + clean data
        response = requests.post(
            "https://overpass-api.de/api/interpreter",
            data={"data": query},
            headers={"User-Agent": "EntertainmentFinder/1.0"},
            timeout=30
        )

        if response.status_code != 200:
            print(f"Overpass Error {response.status_code}: {response.text[:400]}")
            # Try fallback server
            response = requests.post(
                "https://overpass.private.coffee/api/interpreter",
                data={"data": query},
                headers={"User-Agent": "EntertainmentFinder/1.0"},
                timeout=30
            )

        response.raise_for_status()
        data = response.json()

    except requests.Timeout:
        return JsonResponse({"error": "Request timeout. Please try again."}, status=504)
    except Exception as e:
        print("Overpass Exception:", e)
        return JsonResponse({"error": "Failed to fetch places from OpenStreetMap"}, status=502)

    places = []
    for p in data.get("elements", []):
        tags = p.get("tags", {})
        lat = p.get("lat") or p.get("center", {}).get("lat")
        lon = p.get("lon") or p.get("center", {}).get("lon")

        if lat and lon:
            places.append({
                "name": tags.get("name", "Unnamed Place"),
                "lat": float(lat),
                "lon": float(lon),
                "opening_hours": tags.get("opening_hours", "Unknown")
            })

    return JsonResponse({
        "area": area_coord,
        "user": user_coord,
        "places": places[:20]
    })
# ===============================
# GEMINI DESCRIPTION GENERATOR
# ===============================
@csrf_exempt
def gemini_desc(request):
    """Generate smart description using Gemini AI"""
    if request.method != "POST":
        return JsonResponse({"points": []})

    try:
        data = json.loads(request.body)
        area = data.get("area", "Unknown area")
        place_type = data.get("type", "entertainment")
        budget = data.get("budget", "any")
        places = data.get("places", [])

        import google.generativeai as genai

        # Recommended: Move this key to environment variable later
        genai.configure(api_key="AIzaSyAIPp0ou0-3DeXrbePgDBSOVbQf9q0wDqQ")

        model = genai.GenerativeModel("gemini-1.5-flash")

        if places:
            place_names = ", ".join([p.get("name", "") for p in places[:5]])
            place_context = f"Nearby places found: {place_names}"
        else:
            place_context = "No exact places found on map. Suggest good entertainment options in this area."

        prompt = f"""
User wants entertainment suggestions.
Area: {area}
Type: {place_type}
Budget: {budget} INR
{place_context}

IMPORTANT:
- Assume typical Indian city (Chennai) environment.
- Keep suggestions practical and realistic.

Write exactly 20 numbered points (1 to 20).
Each point must be ONE SHORT LINE only.

Cover topics like: budget suitability, atmosphere, crowd level, travel convenience, best time, family friendly, safety, popularity, facilities, recommendation.

Strict Format:
1. ...
2. ...
...
20. ...
"""

        res = model.generate_content(prompt)
        text = res.text.strip() if res.text else ""

        # Parse lines
        lines = [line.strip() for line in text.split("\n") if line.strip() and any(c.isdigit() for c in line[:3])]

        # Ensure exactly 20 points
        while len(lines) < 20:
            n = len(lines) + 1
            lines.append(f"{n}. Good entertainment options available near {area}.")

        return JsonResponse({"points": lines[:20]})

    except Exception as e:
        print("Gemini Error:", str(e))
        return JsonResponse({"points": []})


# ===============================
# OPTIONAL: PARSE NATURAL LANGUAGE QUERY
# ===============================
@csrf_exempt
def parse_query(request):
    """Parse free text query using Gemini"""
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request"}, status=400)

    try:
        text = request.POST.get("query", "").strip()
        if not text:
            return JsonResponse({"error": "No query provided"}, status=400)

        import google.generativeai as genai
        genai.configure(api_key="AIzaSyDyAj2rXdrvwaYf-0ea388-sv3zMnzu6zM")   # Use env var in production

        model = genai.GenerativeModel("gemini-1.5-flash")

        prompt = f"""
Extract structured information from this user query:
"{text}"

Return valid JSON with these keys:
- area
- type
- budget
- user_location

Example: {{"area": "Anna Nagar", "type": "mall", "budget": "medium", "user_location": "Choolaimedu"}}
"""

        res = model.generate_content(prompt)
        response_text = res.text.strip()

        # Clean JSON response
        if response_text.startswith("```json"):
            response_text = response_text.split("```json")[1].split("```")[0]
        elif response_text.startswith("```"):
            response_text = response_text.split("```")[1]

        data = json.loads(response_text)
        return JsonResponse(data)

    except Exception as e:
        print("Parse Query Error:", e)
        return JsonResponse({
            "area": "",
            "type": "",
            "budget": "",
            "user_location": ""
        })