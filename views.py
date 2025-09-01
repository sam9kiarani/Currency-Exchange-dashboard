from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .forms import UserProfileForm
from django.views.decorators.csrf import csrf_exempt
import requests
from django.core.cache import cache
from .models import UserProfile, CurrencyExchange

# Create your views here.
app_id = 'fbe1399bcb3342af9b01432e4c03c328'
url = f'https://openexchangerates.org/api/latest.json?app_id=fbe1399bcb3342af9b01432e4c03c328'
CACHE_TIMEOUT = 60 * 30  # Cache for 1 hour
#list of popular pairs we want to display
currency_codes = ['USD', 'KES', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF', 'CNY']
POPULAR_PAIRS = [(a,b) for a in currency_codes for b in currency_codes if a != b ]

@login_required
def currency_rate(request):
    error = None
    currency_pairs = []

    try:
        #fetch data
        response = requests.get(url)
        rates = response.json().get('rates', {})

        if not rates:
            raise ValueError("No rates found in the response")
        #Add USD manually(not included in rates)
        currencies = sorted(rates.keys())
        if 'USD' not in rates:
            rates['USD'] = 1.0
        #Calculate only popular pairs
        for from_currency, to_currency in POPULAR_PAIRS:
            rate = (rates[to_currency] / rates[from_currency]) * 0.95
            currency_pairs.append({
                "pair": f"{from_currency} - {to_currency}",
                "rate": round(rate, 4)
            })
        
        #Handle form submission
        if request.method == 'POST':
            from_currency = request.POST.get('from_currency')
            to_currency = request.POST.get('to_currency')
            amount = float(request.POST.get('amount', '1'))
            if from_currency and to_currency and amount:
                try:
                    rate = rates[to_currency] / rates[from_currency] 
                    result = {
                        "from_currency": from_currency,
                        "to_currency": to_currency,
                        "rate": round(rate, 4),
                        "amount": amount,
                        "converted_amount": round(amount * rate, 2)
                    }
                except ValueError:
                    error = "Invalid amount entered."
            exchange = CurrencyExchange.objects.create(
                user = request.user,
                from_currency = from_currency,
                to_currency = to_currency,
                amount = amount,
                exchange_rate = rate,
            )
            exchange.save()
            

                    
    except Exception as e:
        error = str(e)
    
    transactions = CurrencyExchange.objects.filter(user=request.user)
    return render(request, 'dashboard.html', {
        'currency_pairs': currency_pairs,
        'error': error,
        'transactions': transactions,
        'result': result if 'result' in locals() else None
    })

def profile(request):

    try:
        profile = UserProfile.objects.filter(user=request.user).first()
    except UserProfile.DoesNotExist:
        profile = None    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            profile = form.save(commit=False)

            #save to model
            profile.county = request.POST.get("county")
            profile.sub_county = request.POST.get("sub_county")

            mandatory_fields = ["first_name", "last_name", "date_of_birth", "county", "sub_county", "phone_number"]
            profile.is_complete = all(getattr(profile, f) for f in mandatory_fields)
            
            profile.save()
            return redirect('success') #Reload in display mode
    else:
        form = UserProfileForm(instance=profile)
    edit_mode = request.GET.get('edit', False)

    return render(request, 'profile.html', {
        'form': form, 
        'profile': profile, 
        'edit_mode': edit_mode,
     })

def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if password != password2:
            return render(request, 'signup.html', {'error': 'Passwords do not match'})
        if User.objects.filter(username=username).exists():
            return render(request, 'signup.html', {'error': 'Username already exists'})
        if User.objects.filter(email=email).exists():
            return render(request, 'signup.html', {'error': 'Email already exists'})
        try:
            user = User.objects.create_user(username=username, email=email, password=password)
            user.save()
            print("User created")
            return redirect('success')
        except Exception as e:
            error = str(e)
    print("Invalid method")
    return render(request, 'signup.html')

def signup_success(request):
    return render(request, 'success.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:

            login(request, user)
            return redirect('/')
        else:
            error = 'Invalid credentials'
            return render(request, 'login.html', {'error': error})
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')
