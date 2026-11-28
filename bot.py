import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler
import random
import json
import os

TOKEN = "9147022896:AAF6ADi1drIXe2JiJrcYuwOTV2YmorZPtME"
MEDIA_DB = "media_db.json"

logging.basicConfig(level=logging.INFO)
CHOOSE_TYPE, CHOOSE_PERSON = range(2)

diyatha_mom = [
    "يا ابن الوسخة القذر، أنا دلوقتي نايم فوق أمك وبطيزها الكبيرة مفتوحة وأنا داخل فيها بقوة وهي بترجيني أفشخها أكتر.",
    "أمك بتتناك مني على السرير ورجليها مرفوعة وبتبكي من النشوة وأنا بدفع في طيزها.",
    "أنا ممسك شعر أمك وبفشخ طيزها الكبيرة وهي بترتجف.",
    "أمك شالت الكلوت وأنا داخل في طيزها وهي بتأنين.",
    "أمك بتركع وبتمصني وبعدين بتفتح طيزها وبتترجاني أفشخها.",
    "يا ابن الوسخة القذر، أنا دلوقتي نايم فوق أمك وبطيزها الكبيرة المدورة مفتوحة على الآخر وأنا داخل فيها بقوة شديدة وهي بترجيني أفشخها أكتر وتصرخ إن طيزها بتاعتي.",
    "أمك بتتناك مني على السرير ورجليها مرفوعة لفوق وبتبكي من النشوة الشديدة وأنا بدفع في طيزها الكبيرة لآخر القضيب.",
    "أنا ممسك شعر أمك من ورا وبفشخ طيزها الكبيرة بقوة وهي بترتجف كلها وبتترجاني أخلّص جواها.",
    "أمك شالت الكلوت الصغير وأنا داخل في طيزها الكبيرة دلوقتي وهي بتأنين بصوت عالي وبتقولي أعمق.",
    "أمك بتركع على الأرض وبتمص قضيبي بعنف وبعدين بتفتح طيزها الكبيرة وبتترجاني أفشخها قدامك.",
    "أمك نايمة على بطنها ورجليها مفتوحة وأنا بضرب طيزها الكبيرة بقوة وهي بتبكي وبتترجاني أكمل.",
    "خلّصت في طيز أمك مرة وهي لسه بترجيني أدخل تاني وأفشخها أكتر، الطيز دي بقت بتاعتي.",
    "أمك بتبعتلي فيديو وهي بتدعك في كسها وبتفتح طيزها وبتقولي تعالى يفشخها.",
    "أمك بتتناك من ورا بقوة وبتصرخ إن طيزها الكبيرة بتتفشخ وعايزة أكتر.",
    "أمك مبلولة أوي وكسمها بينزل وأنا داخل في طيزها وبدفع بقوة وهي بتترجاني متوقفش.",
] * 15

diyatha_sister = [
    "يا ابن القحبة، أختك بتركع وبتمص قضيبي وبعدين بتفتح طيزها الكبيرة وبتترجاني أفشخها.",
    "أختك لابسة الكلوت الوردي وبتفتح رجليها وبتقولي يفشخ طيزي.",
    "أنا داخل في طيز أختك الكبيرة وهي بتبكي من النشوة.",
    "أختك بتبعتلي صورة طيزها وبتترجاني أجي أفشخها.",
    "أختك مبلولة وبتفتح طيزها وبتصرخ ادخل.",
     "يا ابن القحبة، أختك بتركع قدامي وبتمص قضيبي بعنف ولعابها بينزل وبعدين بتفتح طيزها الكبيرة وبتترجاني أفشخها بلا رحمة.",
    "أختك لابسة الكلوت الوردي الصغير وبتفتح رجليها على الآخر وبتقولي يفشخ طيزي الكبيرة دلوقتي يا صاحبي.",
    "أنا داخل في طيز أختك الكبيرة دلوقتي وهي بتبكي من النشوة وبتترجاني أعمق وأقوى.",
    "أختك بتبعتلي صورة طيزها الكبيرة وبتترجاني أجي أفشخها وأنا بعمل كده بقوة.",
    "أختك مبلولة أوي وبتفتح طيزها بإيديها وبتصرخ ادخل فيها دلوقتي.",
    "أختك نايمة على بطنها ورجليها مفتوحة وأنا بفشخ طيزها الكبيرة وهي بترتجف.",
    "أختك بتترجاني أخلّص في طيزها وأنا بعمل كده بقوة.",
    "أختك بتمصني وبتلحس خصيتي وبعدين بتفتح طيزها وبتقولي يفشخها.",
    "طيز أختك كبيرة أوي وأنا بضربها دلوقتي وهي بتصرخ.",
    "أختك بتتناك في طيزها وأنا ممسك شعرها وبدفع بقوة.",
] * 15

neek_sister = [
    "يا أخي، أختك بتترجاك تفشخ طيزها الكبيرة دلوقتي، مبلولة وبتفتح رجليها.",
    "أختك عايزة تتناك في طيزها بقوة وبتترجاك تيجي.",
    "أختك نايمة ورجليها مفتوحة وبتترجاك تفشخ طيزها.",
    "يا أخي، أختك بتترجاك تفشخ طيزها الكبيرة المدورة دلوقتي، مبلولة أوي وبتفتح رجليها وبتقولك ادخل متترددش.",
    "أختك بتبعتلك إنها عايزة تتناك في طيزها بقوة شديدة وبتترجاك تيجي دلوقتي.",
    "أختك نايمة على بطنها ورجليها مفتوحة وبتترجاك تفشخ طيزها الكبيرة.",
    "أختك بتبعتلك صورة طيزها وبتقولك خدها دلوقتي.",
    "أختك مبلولة وبتترجاك تفشخها بلا رحمة.",
    "أختك بتفتح طيزها وبتترجاك تدخل فيها بقوة.",
    "أختك عايزة تتفشخ في طيزها وبتقولك يلا.",
    "أختك بتبكي وبتترجاك تفشخ طيزها أكتر.",
    "أختك لابسة كلوت وبتترجاك تشيله وتفشخها.",
    "أختك بتقولك طيزها بتاعتك النهاردة.",
] * 10

neek_uncle_wife = [
    "مرات خالك بتترجاك تفشخ طيزها الكبيرة.",
    "مرات خالك بتفتح رجليها وبتترجاك تدخل فيها.",
    "مرات خالك بتترجاك تفشخ طيزها الكبيرة، عارفة إنك ابن أخوها وبتقولك خدني.",
    "مرات خالك بتفتح رجليها وبتترجاك تدخل في طيزها بقوة.",
    "مرات خالك عايزة تتفشخ وبتترجاك متخافش.",
    "مرات خالك مبلولة وبتترجاك تفشخ طيزها.",
    "مرات خالك بتبعتلك صورة وبتقولك تعالى.",
    "مرات خالك نايمة وبتترجاك تفشخها.",
    "مرات خالك بتفتح طيزها وبتقولك ادخل.",
    "مرات خالك بتترجاك أعمق في طيزها.",
    "مرات خالك عايزة تتناك بقوة منك.",
    "مرات خالك بتقولك طيزها مستنياك.",
] * 15

neek_aunt_mona = [
    "خالتك منى بتترجاك تفشخ طيزها الكبيرة.",
    "خالتك منى مبلولة وبتترجاك تفشخها.",
      "خالتك منى بتترجاك تفشخ طيزها الكبيرة أوي، بتفتحها لك وبتقولك يلا يا ابن أختي.",
    "خالتك منى مبلولة وبتترجاك تفشخها دلوقتي بلا رحمة.",
    "خالتك منى بتبعتلك إنها عايزة طيزها تتفشخ منك.",
    "خالتك منى نايمة ورجليها مفتوحة وبتترجاك.",
    "خالتك منى بتفتح طيزها وبتقولك ادخل فيها.",
    "خالتك منى بتترجاك تفشخها بقوة.",
    "خالتك منى عايزة تتناك في طيزها النهاردة.",
    "خالتك منى بتبكي وبتترجاك أكتر.",
    "خالتك منى لابسة كلوت وبتترجاك تشيله.",
    "خالتك منى بتقولك خد طيزي.",
] * 15

neek_taysir = [
    "أخت مراتك تيسير بتترجاك تفشخ طيزها.",
    "تيسير بتفتح طيزها وبتترجاك تدخل.",
     "أخت مراتك تيسير بتترجاك تفشخ طيزها الكبيرة، وبتقولك مراتك مش هتعرف.",
    "تيسير بتفتح طيزها وبتترجاك تدخل فيها بقوة.",
    "تيسير عايزة تتناك في طيزها وبتترجاك تعالى.",
    "تيسير مبلولة وبتترجاك تفشخها.",
    "تيسير بتبعتلك صورة طيزها.",
    "تيسير نايمة وبتترجاك تفشخ طيزها.",
    "تيسير بتفتح رجليها وبتقولك ادخل.",
    "تيسير بتترجاك أعمق.",
    "تيسير عايزة تتفشخ بلا رحمة.",
    "تيسير بتقولك طيزها بتاعتك.",
] * 15

neek_brother_wife = [
    "مرات أخوك بتترجاك تفشخ طيزها الكبيرة.",
    "مرات أخوك مبلولة وبتترجاك تفشخها.",
     "مرات أخوك بتترجاك تفشخ طيزها الكبيرة، وبتقولك أخوك نايم.",
    "مرات أخوك مبلولة وبتترجاك تفشخها دلوقتي.",
    "مرات أخوك بتفتح رجليها وبتقولك ادخل في طيزي.",
    "مرات أخوك عايزة تتناك بقوة منك.",
    "مرات أخوك بتبعتلك إنها مستنياك.",
    "مرات أخوك نايمة وبتترجاك تفشخ طيزها.",
    "مرات أخوك بتفتح طيزها وبتقولك يلا.",
    "مرات أخوك بتترجاك متخافش.",
    "مرات أخوك عايزة تتفشخ النهاردة.",
    "مرات أخوك بتقولك خدني.",
] * 15

def load_media():
    if not os.path.exists(MEDIA_DB):
        return []
    with open(MEDIA_DB, "r") as f:
        return json.load(f)

def save_media(data):
    with open(MEDIA_DB, "w") as f:
        json.dump(data, f)

async def start_ma7arem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أرسل 1 للدياثة\nأرسل 2 للنيك")
    return CHOOSE_TYPE

async def choose_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if text == "1":
        context.user_data["type"] = "diyatha"
        await update.message.reply_text("1 - الأم\n2 - الأخت")
        return CHOOSE_PERSON
    elif text == "2":
        context.user_data["type"] = "neek"
        await update.message.reply_text("1 - أختك\n2 - مرات خالك\n3 - خالتك منى\n4 - تيسير\n5 - مرات أخوك")
        return CHOOSE_PERSON
    else:
        await update.message.reply_text("أرسل 1 أو 2")
        return CHOOSE_TYPE

async def choose_person(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text.strip()
    typ = context.user_data.get("type")
    messages_list = []

    if typ == "diyatha":
        if choice == "1":
            messages_list = diyatha_mom
        elif choice == "2":
            messages_list = diyatha_sister
    elif typ == "neek":
        mapping = {
            "1": neek_sister,
            "2": neek_uncle_wife,
            "3": neek_aunt_mona,
            "4": neek_taysir,
            "5": neek_brother_wife,
        }
        messages_list = mapping.get(choice, [])

    if not messages_list:
        await update.message.reply_text("اختيار غلط")
        return ConversationHandler.END

    await update.message.reply_text(random.choice(messages_list))

    media = load_media()
    if media:
        recent = context.user_data.get("recent", [])
        available = [m for m in media if m["file_id"] not in recent[-10:]]
        if not available:
            available = media
        item = random.choice(available)
        recent.append(item["file_id"])
        context.user_data["recent"] = recent[-10:]
        try:
            if item["type"] == "photo":
                await update.message.reply_photo(item["file_id"])
            elif item["type"] == "video":
                await update.message.reply_video(item["file_id"])
            elif item["type"] == "animation":
                await update.message.reply_animation(item["file_id"])
        except:
            pass

    return ConversationHandler.END

async def handle_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    file_id = None
    mtype = None
    if msg.photo:
        file_id = msg.photo[-1].file_id
        mtype = "photo"
    elif msg.video:
        file_id = msg.video.file_id
        mtype = "video"
    elif msg.animation:
        file_id = msg.animation.file_id
        mtype = "animation"
    if file_id:
        media = load_media()
        media.append({"file_id": file_id, "type": mtype})
        save_media(media)
        await msg.reply_text("اتحفظ")

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("اتلغى")
    return ConversationHandler.END

def main():
    app = Application.builder().token(TOKEN).build()
    conv = ConversationHandler(
        entry_points=[
    CommandHandler("ma7arem", start_ma7arem),
    CommandHandler("6", start_ma7arem),
],
        states={
            CHOOSE_TYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, choose_type)],
            CHOOSE_PERSON: [MessageHandler(filters.TEXT & ~filters.COMMAND, choose_person)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    app.add_handler(conv)
    app.add_handler(MessageHandler(filters.PHOTO | filters.VIDEO | filters.ANIMATION, handle_media))
    app.run_polling()

if __name__ == "__main__":
    main()
