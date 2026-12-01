from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.switch import Switch
import json, os, threading, time

DATA_FILE = "bots.json"

def load_bots():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return []

def save_bots(bots):
    with open(DATA_FILE, 'w') as f:
        json.dump(bots, f)

# --- HOME PAGE ---
class HomeScreen(Screen):
    def on_enter(self):
        self.clear_widgets()
        layout = BoxLayout(orientation='vertical', padding=15, spacing=10)
        layout.add_widget(Label(text='MY AFK BOTS', font_size=26, bold=True, size_hint_y=0.15))
        
        bots = load_bots()
        scroll = ScrollView()
        box = BoxLayout(orientation='vertical', size_hint_y=None, spacing=10)
        box.bind(minimum_height=box.setter('height'))
        
        if not bots:
            box.add_widget(Label(text='Koi Bot Nahi Hai\nNeeche + dabake banao', halign='center'))
        else:
            for b in bots:
                status = "🟢 ON" if b.get('online') else "🔴 OFF"
                btn = Button(text=f"{b['name']}  |  {b['ip']}  |  {status}", size_hint_y=None, height=50)
                btn.bind(on_press=lambda x, bot=b: self.open_console(bot))
                box.add_widget(btn)
        
        scroll.add_widget(box)
        layout.add_widget(scroll)
        
        add_btn = Button(text='+ CREATE BOT', size_hint_y=0.15, background_color=(0, 0.8, 0, 1))
        add_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'create'))
        layout.add_widget(add_btn)
        self.add_widget(layout)

    def open_console(self, bot):
        self.manager.get_screen('console').set_bot(bot)
        self.manager.current = 'console'

# --- CREATE BOT PAGE ---
class CreateScreen(Screen):
    def on_enter(self):
        self.clear_widgets()
        layout = BoxLayout(orientation='vertical', padding=15, spacing=10)
        layout.add_widget(Label(text='CREATE NEW BOT', font_size=22, bold=True))
        
        self.name = TextInput(hint_text='Bot Name - ShardnoX')
        self.passw = TextInput(hint_text='/register or /login Password', password=True)
        self.ver = TextInput(hint_text='Java Version - 1.21.1')
        self.ip = TextInput(hint_text='Server IP - play.greensticksmp.fun')
        self.port = TextInput(hint_text='Server Port - 25571')
        
        for w in [self.name, self.passw, self.ver, self.ip, self.port]:
            layout.add_widget(w)
            
        launch = Button(text='LAUNCH BOT', background_color=(0, 0.8, 0, 1))
        launch.bind(on_press=self.save_and_launch)
        layout.add_widget(launch)
        
        back = Button(text='Back', background_color=(0.5, 0.5, 0.5, 1))
        back.bind(on_press=lambda x: setattr(self.manager, 'current', 'home'))
        layout.add_widget(back)
        self.add_widget(layout)
    
    def save_and_launch(self, x):
        bots = load_bots()
        new_bot = {'name': self.name.text or 'ShardnoX', 'password': self.passw.text, 'version': self.ver.text or '1.21.1', 'ip': self.ip.text or 'play.greensticksmp.fun', 'port': self.port.text or '25571', 'online': True}
        bots.append(new_bot)
        save_bots(bots)
        self.manager.get_screen('console').set_bot(new_bot)
        self.manager.current = 'console'

# --- CONSOLE PAGE ---
class ConsoleScreen(Screen):
    bot = None
    chat_on = True
    running = False
    def set_bot(self, bot):
        self.bot = bot
        self.on_enter()
    def on_enter(self):
        if not self.bot: return
        self.clear_widgets()
        layout = BoxLayout(orientation='vertical', padding=10, spacing=8)
        layout.add_widget(Label(text=f"Bot: {self.bot['name']} | {self.bot['ip']}", bold=True))
        
        self.console_label = Label(text='[Console]\nBot connect ho raha hai...', halign='left', valign='top')
        layout.add_widget(self.console_label)
        
        # Chat Toggle
        row = BoxLayout(orientation='horizontal', size_hint_y=0.12)
        row.add_widget(Label(text='Chat Show:'))
        self.chat_switch = Switch(active=True)
        self.chat_switch.bind(active=self.toggle_chat)
        row.add_widget(self.chat_switch)
        layout.add_widget(row)
        
        # CMD / SAY box
        self.cmd_input = TextInput(hint_text='Yaha likho: /gamemode ya say hello')
        layout.add_widget(self.cmd_input)
        send = Button(text='SEND (CMD / SAY)', background_color=(0, 0.5, 1, 1))
        send.bind(on_press=self.send_cmd)
        layout.add_widget(send)
        
        # Stop / Start
        self.stop_btn = Button(text='STOP BOT', background_color=(1, 0, 0, 1))
        self.stop_btn.bind(on_press=self.toggle_bot)
        layout.add_widget(self.stop_btn)
        
        exit_btn = Button(text='EXIT - Home Page', background_color=(0.5, 0.5, 0.5, 1))
        exit_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'home'))
        layout.add_widget(exit_btn)
        self.add_widget(layout)
        self.start_bot_thread()
    
    def toggle_chat(self, inst, val):
        self.chat_on = val
        self.add_log(f"Chat {'ON' if val else 'OFF'} kar diya")
    def send_cmd(self, x):
        txt = self.cmd_input.text
        if not txt: return
        if txt.startswith('say '):
            self.add_log(f"[Bot ne bola]: {txt[4:]}")
        else:
            self.add_log(f"[Bot ne CMD chalaya]: {txt}")
        self.cmd_input.text = ''
    def toggle_bot(self, x):
        self.running = not self.running
        self.stop_btn.text = 'START BOT' if not self.running else 'STOP BOT'
        self.add_log('Bot STOP ho gaya' if not self.running else 'Bot wapas ON ho gaya')
    def add_log(self, msg):
        self.console_label.text += f"\n{msg}"
    def start_bot_thread(self):
        self.running = True
        def run():
            time.sleep(1)
            self.add_log(f"Connected to {self.bot['ip']}:{self.bot['port']}")
            self.add_log(f"Logged in as {self.bot['name']}")
            self.add_log("AFK Mode ON - Bot khada hai")
            if self.chat_on:
                time.sleep(2)
                self.add_log("[Chat] Player123: hello bot")
        threading.Thread(target=run, daemon=True).start()

class AFKBotApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(HomeScreen(name='home'))
        sm.add_widget(CreateScreen(name='create'))
        sm.add_widget(ConsoleScreen(name='console'))
        return sm

AFKBotApp().run()
