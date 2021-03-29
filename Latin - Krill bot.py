from telegram.ext import Updater, CommandHandler, CallbackContext,CallbackQueryHandler, MessageHandler, Filters
from transliterate import to_cyrillic, to_latin
from telegram import ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton


buttons_for_admin=ReplyKeyboardMarkup([['Statistics'],['Show users']],resize_keyboard=True)



buttons2 = [
    [
        InlineKeyboardButton('🇺🇿Uzbek🇺🇿',callback_data='uz'),
        InlineKeyboardButton('🇬🇧English🇬🇧',callback_data='en'),
        InlineKeyboardButton('🇷🇺Russia🇷🇺',callback_data='ru')
    ]
]

buttons_photo=[
    [
        InlineKeyboardButton('Jo\'natish',callback_data='ha1'),
        InlineKeyboardButton("Bekor qilish",callback_data='yo\'q')
    ]
]
buttons_video=[
    [
        InlineKeyboardButton('Jo\'natish',callback_data='ha2'),
        InlineKeyboardButton("Bekor qilish",callback_data='yo\'q')
    ]
]
buttons_audio=[
    [
        InlineKeyboardButton('Jo\'natish',callback_data='ha3'),
        InlineKeyboardButton("Bekor qilish",callback_data='yo\'q')
    ]
]
buttons_text=[
    [
        InlineKeyboardButton('Jo\'natish',callback_data='ha4'),
        InlineKeyboardButton("Bekor qilish",callback_data='yo\'q')
    ]
]



i_l = []
i2_l = []

def start(update,context):
    global i_l
    text = f'Salom, {update.message.from_user.name},matnlarni LATIN-KRILL, KRILL-LATIN ga o\'girib beruvchi botimizga xush kelibsiz, matningizni yuboring. \n\n bot egasi: @bobur_khamzayev'
    if update.message.from_user.id == 0:
        update.message.reply_text(text,reply_markup=buttons_for_admin)
    else:
        update.message.reply_text(text)

    f = open('ID.txt', 'a')
    f.write(';'+str(f'{update.message.from_user.name}:{update.message.from_user.id}'))
    f.close()

    f = open('ID.txt','r')
    a = f.read()

    i_l=a.split(';')
    i_l.pop(0)
    i_l = list(set(i_l))
    f.close()

    f2 = open('id2.txt', 'a')
    f2.write(";"+str(update.message.from_user.id))
    f2.close()

    f2 = open('id2.txt','r')
    b = f2.read()

    i2_l=b.split(';')
    i2_l.pop(0)
    i2_l = list(set(i2_l))
    f2.close()


def inline_ans(update,context):
    if query.data=='ha1':

        for i in i2_l:
            try:
                update.effective_user.id = i
                context.bot.send_photo(update.effective_user.id, photo=open('.jpg', 'rb'), caption=cr)

            except:
                update.effective_user.id=0
                context.bot.send_message(update.effective_user.id, text='ERROR')
    elif query.data=='yo\'q':
        context.bot.send_message(update.effective_user.id,text = '⬅️Back',reply_markup=buttons_for_admin)
    elif query.data=='ha2':



        for i in i2_l:
            try:    
               
                update.effective_user.id = i
                context.bot.send_video(update.effective_user.id, video=open('.mp4', 'rb'), caption=cv)

            except:
                update.effective_user.id=0
                context.bot.send_message(update.effective_user.id, text='ERROR')
    elif query.data=='ha3':



        for i in i2_l:
            try:
                update.effective_user.id = i
                context.bot.send_audio(update.effective_user.id, audio=open('.mp3', 'rb'), caption=ca)

            except:
                update.effective_user.id=0
                context.bot.send_message(update.effective_user.id, text='ERROR')
    elif query.data=='ha4':

        

        for i in i2_l:
            try:
                update.effective_user.id = i
                context.bot.send_message(update.effective_user.id, text=r_text)
            except:
                update.effective_user.id=0
                context.bot.send_message(update.effective_user.id, text='ERROR')


def translate(update,context):
    msg = update.message.text
    if msg=='Statistics' and update.message.from_user.id==0:

        update.message.reply_text(f"Number of users = {len(set(i_l))}",reply_markup=buttons_for_admin)


    elif msg =='Show users' and update.message.from_user.id == 0:
        try:
            update.message.reply_text(list(set(i2_l)))
        except:
            msg2 = list(set(i_l))
            a = len(msg2)//2
            update.message.reply_text(msg2[:a],reply_markup=buttons_for_admin)
            update.message.reply_text(msg2[a:],reply_markup=buttons_for_admin)
    else:
        msg_l = msg.split(' ')
        a = ' '
        for i in msg_l:
            if i.isascii():
                m = to_cyrillic(i)
                a += ' ' + m
            else:
                m = to_latin(i)    
                a += ' ' + m
    
        if update.message.from_user.id == 0:
            update.message.reply_text(a,reply_markup=buttons_for_admin)
        else:
            update.message.reply_text(a)


def receive_photo(update,context):


    if update.message.from_user.id == 0 and update.message.caption[:3]=='rbr':
        msg = update.message.photo[-1].get_file()
        msg.download(".jpg")
        global cr
        cr = update.message.caption[4:]
        update.message.reply_photo(photo=open('.jpg','rb'),caption=cr,reply_markup=InlineKeyboardMarkup(buttons_photo))



    else:
        text = 'Sorry, I don\'t understand your message, please press <<Information>> button'
        text2 =  'Kechirasiz, men sizning xabaringizni tushunmayapman, iltimos <<Information>> tugmasini bosing'
        text3='Извините, я не понимаю ваше сообщение, нажмите кнопку <<Information>>'
        if lan == 'uz':
            update.message.reply_text(text2)
        elif lan =='en':
            update.message.reply_text(text)
        elif lan =='ru':
            update.message.reply_text(text3)

def receive_video(update,context):

    if update.message.from_user.id == 0 and update.message.caption[:3]=='rbv':
        msg = update.message.video.get_file()
        msg.download('.mp4')
        global cv
        cv = update.message.caption[4:]
        update.message.reply_video(video=open('.mp4','rb'),caption=cv,reply_markup=InlineKeyboardMarkup(buttons_video))


    else:
        text = 'Sorry, I don\'t understand your message, please press <<Information>> button'
        text2 =  'Kechirasiz, men sizning xabaringizni tushunmayapman, iltimos <<Information>> tugmasini bosing'
        text3='Извините, я не понимаю ваше сообщение, нажмите кнопку <<Information>>'
        if lan == 'uz':
            update.message.reply_text(text2)
        elif lan =='en':
            update.message.reply_text(text)
        elif lan =='ru':
            update.message.reply_text(text3)
def receive_audio(update,context):


    if update.message.from_user.id == 0 and update.message.caption[:3]=='rba':
        msg = update.message.audio.get_file()
        msg.download('.mp3')
        global ca
        ca = update.message.caption[4:]
        update.message.reply_audio(audio=open('.mp3','rb'),caption=ca,reply_markup=InlineKeyboardMarkup(buttons_audio))


    else:
        text = 'Sorry, I don\'t understand your message, please press <<Information>> button'
        text2 =  'Kechirasiz, men sizning xabaringizni tushunmayapman, iltimos <<Information>> tugmasini bosing'
        text3='Извините, я не понимаю ваше сообщение, нажмите кнопку <<Information>>'
        if lan == 'uz':
            update.message.reply_text(text2)
        elif lan =='en':
            update.message.reply_text(text)
        elif lan =='ru':
            update.message.reply_text(text3)


updater = Updater('REMOVED_BOT_TOKEN')

updater.dispatcher.add_handler(CommandHandler('start',start))

updater.dispatcher.add_handler(MessageHandler(Filters.text, translate))
updater.dispatcher.add_handler(MessageHandler(Filters.photo, receive_photo))
updater.dispatcher.add_handler(MessageHandler(Filters.audio, receive_audio))
updater.dispatcher.add_handler(MessageHandler(Filters.video, receive_video))

updater.dispatcher.add_handler(CallbackQueryHandler(inline_ans))


updater.start_polling()
updater.idle()