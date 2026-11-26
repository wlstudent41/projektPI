from django.shortcuts import render
from django.http import HttpResponse
from django.http import JsonResponse
import datetime
import json
from . import models

# Create your views here.
def LandingPage(request):
    return render(request, "main.html", {})

def ReturnMusic(request):
    if request.method == "GET":
        musicObjects = models.Music.objects.all()
        print(musicObjects)

        filterTitle = request.GET.get("title", "").strip()
        if filterTitle != "":
            musicObjects = musicObjects.filter(title__icontains=filterTitle)
        print(musicObjects)

        filterAlbum = request.GET.get("album", "").strip()
        if filterAlbum != "":
            musicObjects = musicObjects.filter(album__icontains=filterAlbum)
        print(musicObjects)

        filterArtist = request.GET.get("artist", "").strip()
        if filterArtist != "":
            musicObjects = musicObjects.filter(artist__icontains=filterArtist)
        print(musicObjects)


        # DODANe order_by dla api
        orderAsc = request.GET.get("order_asc", "").strip()
        if orderAsc != "":
            musicObjects = musicObjects.order_by("title")
        
        orderDesc = request.GET.get("order_desc", "").strip()
        if orderDesc != "":
            musicObjects = musicObjects.order_by("-title")

        # dodane ograniczenie do wybranej liczby zwracanych rekordow, z obsluga bledow
        limitTo = request.GET.get("limit", "").strip()
        if limitTo != "":
            try:
                limitTo = int(limitTo)
                musicObjects = musicObjects[:limitTo]
            except:
                print("Cos poszlo nie tak przy braniu limit rekordow")
            

        musics = list(musicObjects.values())
        print(musics)
        
        return JsonResponse(musics, safe=False)
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        album = request.POST.get("album", "").strip()
        artist = request.POST.get("artist", "").strip()
        plays = request.POST.get("plays", "").strip()

        if not title and not album and not artist:
            try:
                body_data = json.loads(request.body)
                title = str(body_data.get("title", "")).strip()
                album = str(body_data.get("album", "")).strip()
                artist = str(body_data.get("artist", "")).strip()
                plays = str(body_data.get("plays", "")).strip()
            except:
                pass
        
        if not title or not album or not artist or not plays:
            return JsonResponse(
                {"success": False, "error": "All fields are required and must be valid."}, 
                status=400
            )
        try:
            new_music = models.Music(
                title=title,
                album=album,
                artist=artist,
                plays=plays,
                released=datetime.datetime.today().strftime('%Y-%m-%d')
            )
            new_music.save()

            return JsonResponse({
                "success": True, 
                "message": "Music object created successfully!",
                "id": new_music.id,
                "title": new_music.title,
                "album": new_music.album,
                "artist": new_music.artist
            }, status=201)

        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)