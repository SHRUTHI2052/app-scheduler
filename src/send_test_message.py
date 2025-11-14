from .api_whatsapp import send_whatsapp_text

if __name__ == '__main__':
    import sys
    if len(sys.argv) < 3:
        print('Usage: python -m src.send_test_message <e164_phone> "message"')
        sys.exit(1)
    to = sys.argv[1]
    msg = sys.argv[2]
    print('Sending:', to, msg)
    print(send_whatsapp_text(to, msg))
