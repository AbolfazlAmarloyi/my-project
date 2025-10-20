# quran/management/commands/link_audio.py

import os
from django.core.management.base import BaseCommand
from django.core.files import File
from quran.models import Ayah, Reciter, AudioFile # ۱. استفاده از مدل صحیح AudioFile

class Command(BaseCommand):
    help = 'Links audio files from a temporary folder to the corresponding Ayahs and Reciter.'

    def add_arguments(self, parser):
        parser.add_argument('reciter_name', type=str, help='The name of the reciter for the audio files.')
        parser.add_argument('audio_folder', type=str, help='The path to the folder containing the audio files.')

    def handle(self, *args, **kwargs):
        reciter_name = kwargs['reciter_name']
        audio_folder = kwargs['audio_folder']

        reciter, created = Reciter.objects.get_or_create(name=reciter_name)
        if created:
            self.stdout.write(self.style.SUCCESS(f"Reciter '{reciter_name}' was created."))
        else:
            self.stdout.write(f"Found existing reciter: '{reciter_name}'")

        if not os.path.isdir(audio_folder):
            self.stderr.write(self.style.ERROR(f"Folder '{audio_folder}' not found."))
            return

        self.stdout.write("Starting to link audio files...")
        linked_count = 0
        skipped_count = 0
        
        for filename in sorted(os.listdir(audio_folder)):
            if filename.endswith(".mp3"):
                try:
                    surah_num = int(filename[0:3])
                    ayah_num = int(filename[3:6])
                    
                    ayah = Ayah.objects.get(surah__number=surah_num, number_in_surah=ayah_num)
                    
                    # ۲. چک کردن مدل صحیح AudioFile
                    if AudioFile.objects.filter(ayah=ayah, reciter=reciter).exists():
                        skipped_count += 1
                        continue

                    file_path = os.path.join(audio_folder, filename)
                    with open(file_path, 'rb') as audio_file_content:
                        django_file = File(audio_file_content, name=filename)
                        # ۳. ساخت آبجکت از مدل صحیح AudioFile
                        AudioFile.objects.create(ayah=ayah, reciter=reciter, audio_file=django_file)
                        linked_count += 1
                        self.stdout.write(f"  > Linked {filename} to Surah {surah_num}, Ayah {ayah_num}")

                except Ayah.DoesNotExist:
                    self.stderr.write(self.style.ERROR(f"  > Could not find Ayah for {filename}. Skipping."))
                except Exception as e:
                    self.stderr.write(self.style.ERROR(f"  > An error occurred with {filename}: {e}"))
        
        self.stdout.write(self.style.SUCCESS(f"\nProcess finished. Linked: {linked_count} files. Skipped (already existing): {skipped_count} files."))