import traceback
modules = ['model.main', 'model.chatbot.model', 'model.chatbot.data']
for m in modules:
    try:
        mod = __import__(m, fromlist=['*'])
        print(m, 'OK')
    except Exception as e:
        print(m, 'FAILED')
        traceback.print_exc()
