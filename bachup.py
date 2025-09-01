def profile(request):

    profile = UserProfile.objects.filter(user=request.user).first()
    edit_mode = request.GET.get("edit") == "true" #Only edit if explicitly requested
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            profile = form.save(commit=False)

            #save to model
            profile.county = request.POST.get("county")
            profile.sub_county = request.POST.get("sub_county")
            profile.save()
            return redirect('profile') #Reload in display mode
        else:
            form = UserProfileForm(instance=profile)

    #is_complete = bool(profile.first_name and profile.last_name and profile.country)

    return render(request, 'profile.html', {'form': form, 'profile': profile, 'edit_mode': edit_mode})