from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3, hashlib, json, time, os

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

DB_PATH = os.environ.get("DB_PATH", "clicker.db")

HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Кликер</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0d0d1a;color:#e8e8f0;font-family:Arial,sans-serif;min-height:100vh;font-size:14px}
#root{max-width:980px;margin:0 auto;padding:10px}
#auth-screen{display:flex;align-items:center;justify-content:center;min-height:90vh}
.auth-card{background:#1a1a2e;border:1px solid #333;border-radius:14px;padding:32px;width:100%;max-width:360px;text-align:center}
.auth-title{font-size:26px;font-weight:bold;color:#ffd166;margin-bottom:6px}
.auth-sub{color:#666;font-size:13px;margin-bottom:22px}
.auth-tabs{display:flex;margin-bottom:16px;background:#111128;border-radius:8px;padding:3px;gap:3px}
.atab{flex:1;padding:8px;border:none;background:transparent;color:#666;cursor:pointer;border-radius:6px;font-size:13px;font-weight:bold}
.atab.on{background:#7c6af7;color:#fff}
.finp{width:100%;padding:10px 12px;border-radius:8px;border:1px solid #444;background:#111128;color:#eee;font-size:14px;outline:none;margin-bottom:9px;display:block}
.finp:focus{border-color:#7c6af7}
.fbtn{width:100%;padding:12px;border-radius:9px;border:none;background:#7c6af7;color:#fff;font-size:15px;font-weight:bold;cursor:pointer}
.fbtn:hover{background:#9080ff}
.fbtn:disabled{opacity:.5;cursor:not-allowed}
.ferr{color:#e74c3c;font-size:13px;margin-top:8px;min-height:18px}
#hdr{background:#1a1a2e;border-radius:12px;padding:10px 16px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;border:1px solid #333}
#coins-big{font-size:22px;font-weight:bold;color:#ffd166}
#cps-line{font-size:12px;color:#888;margin-top:2px}
.hbtns{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.hbtn{padding:5px 12px;border-radius:7px;border:1px solid #444;background:transparent;color:#aaa;cursor:pointer;font-size:12px}
.hbtn:hover{border-color:#ffd166;color:#ffd166}
.hbtn.red:hover{border-color:#e74c3c;color:#e74c3c}
#hdr-user{font-size:13px;color:#7c6af7;font-weight:bold;padding:4px 10px;border:1px solid rgba(124,106,247,.3);border-radius:6px}
.sdot{display:inline-block;width:7px;height:7px;border-radius:50%;background:#2ecc71;margin-left:4px;vertical-align:middle;opacity:0;transition:opacity .4s}
.sdot.on{opacity:1}
#tabs{display:flex;gap:5px;margin-bottom:10px;background:#1a1a2e;padding:5px;border-radius:10px;border:1px solid #333;flex-wrap:wrap}
.tab{flex:1;min-width:55px;padding:7px 4px;border-radius:7px;border:none;background:transparent;color:#666;cursor:pointer;font-size:11px;font-weight:bold}
.tab:hover{background:#222;color:#ccc}
.tab.on{background:#7c6af7;color:#fff}
.panel{display:none}
#p-click{grid-template-columns:1fr 1fr;gap:10px}
#click-left{background:#1a1a2e;border-radius:12px;border:1px solid #333;padding:20px 14px;display:flex;flex-direction:column;align-items:center;gap:12px}
#coin-btn{width:120px;height:120px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#ffe080,#f0a500 60%,#c8860a);border:4px solid #c8860a;font-size:36px;font-weight:bold;color:#7a4200;cursor:pointer;display:flex;align-items:center;justify-content:center;user-select:none;box-shadow:0 0 24px rgba(240,165,0,.35);transition:transform .08s}
#coin-btn:active{transform:scale(.87)}
#cpow{font-size:14px;font-weight:bold;color:#ffd166}
#ptbox{position:relative;height:0;width:100%;pointer-events:none}
.pt{position:absolute;font-size:13px;font-weight:bold;color:#ffd166;pointer-events:none;animation:fly .9s ease-out forwards}
@keyframes fly{0%{opacity:1;transform:translateY(0)}100%{opacity:0;transform:translateY(-60px)}}
#upg-wrap{background:#1a1a2e;border-radius:12px;border:1px solid #333;padding:12px}
#upg-wrap h3{font-size:11px;color:#555;text-transform:uppercase;letter-spacing:.07em;margin-bottom:8px}
#upg-list{display:flex;flex-direction:column;gap:5px;max-height:460px;overflow-y:auto}
#upg-list::-webkit-scrollbar{width:3px}
#upg-list::-webkit-scrollbar-thumb{background:#444;border-radius:2px}
.uc{background:#111128;border:1px solid #2a2a3e;border-radius:8px;padding:8px 10px;display:flex;align-items:center;gap:7px}
.uc.yes{border-color:rgba(240,165,0,.5)}
.usym{font-size:12px;width:26px;text-align:center;flex-shrink:0;color:#ffd166;font-weight:bold;background:#222;border-radius:4px;padding:2px 0}
.uinf{flex:1;min-width:0}
.unam{font-size:12px;font-weight:bold;color:#ddd}
.udsc{font-size:10px;color:#555;margin-top:1px}
.ucnt{font-size:11px;color:#888;background:#1a1a2e;border-radius:5px;padding:2px 6px;min-width:26px;text-align:center;flex-shrink:0;border:1px solid #333}
.ubuy{padding:5px 10px;border-radius:6px;border:1px solid #555;background:transparent;color:#ffd166;font-size:11px;cursor:pointer;flex-shrink:0;white-space:nowrap;font-weight:bold}
.ubuy:hover{background:rgba(240,165,0,.15);border-color:#ffd166}
.ubuy.cant{opacity:.3;cursor:not-allowed;color:#888;border-color:#333}
.umx{font-size:10px;color:#7c6af7;font-weight:bold;padding:4px 8px;flex-shrink:0}
#p-roul{grid-template-columns:auto 1fr;gap:10px;align-items:start}
#wheel-box{background:#1a1a2e;border-radius:12px;border:1px solid #333;padding:16px;display:flex;flex-direction:column;align-items:center;gap:7px}
canvas{border-radius:50%;display:block}
#wptr{width:0;height:0;border-left:9px solid transparent;border-right:9px solid transparent;border-top:20px solid #ffd166}
#roul-card{background:#1a1a2e;border-radius:12px;border:1px solid #333;padding:14px;display:flex;flex-direction:column;gap:10px}
.rlbl{font-size:10px;color:#555;text-transform:uppercase;letter-spacing:.06em;margin-bottom:4px}
.chips{display:flex;gap:5px;flex-wrap:wrap}
.chip{padding:4px 10px;border-radius:18px;border:1px solid #444;background:#111128;color:#aaa;font-size:12px;cursor:pointer}
.chip:hover,.chip.on{border-color:#ffd166;color:#ffd166;background:rgba(240,165,0,.1)}
#bet-in{width:100%;padding:7px 10px;border-radius:7px;border:1px solid #444;background:#111128;color:#eee;font-size:13px;outline:none;margin-top:6px}
#bet-in:focus{border-color:#7c6af7}
.cbrow{display:grid;grid-template-columns:1fr 1fr 1fr;gap:7px}
.cbtn{padding:11px 4px;border-radius:9px;border:3px solid transparent;cursor:pointer;font-size:12px;font-weight:bold;text-align:center;color:#fff;line-height:1.5}
#cb-red{background:#c0392b}
#cb-black{background:#2a2a2a;border-color:#555}
#cb-green{background:#27ae60}
.cbtn.on{border-color:#ffd166;box-shadow:0 0 12px rgba(255,209,102,.3)}
#spin-btn{padding:11px;border-radius:9px;border:none;background:#7c6af7;color:#fff;font-size:14px;font-weight:bold;cursor:pointer}
#spin-btn:hover:not([disabled]){background:#9080ff}
#spin-btn[disabled]{opacity:.4;cursor:not-allowed}
#r-res{padding:9px 11px;border-radius:8px;background:#111128;border:1px solid #2a2a3e;font-size:13px;min-height:38px;display:flex;align-items:center}
.rwin{color:#2ecc71;font-weight:bold}.rlose{color:#e74c3c;font-weight:bold}
#r-hist{display:flex;gap:3px;flex-wrap:wrap;margin-top:2px}
.hdot{width:20px;height:20px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:9px;font-weight:bold;color:#fff;flex-shrink:0}
#p-chat{flex-direction:column;gap:8px}
#chat-status{font-size:12px;color:#666}
#chat-box{background:#1a1a2e;border-radius:12px;border:1px solid #333;height:340px;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:6px}
#chat-box::-webkit-scrollbar{width:4px}
#chat-box::-webkit-scrollbar-thumb{background:#444;border-radius:2px}
.cmsg{padding:7px 10px;border-radius:8px;background:#111128;border:1px solid #2a2a3e}
.cmsg.mine{background:rgba(124,106,247,.07);border-color:rgba(124,106,247,.25)}
.cmsg-top{display:flex;align-items:baseline;gap:6px;margin-bottom:3px}
.cmsg-nick{font-size:12px;font-weight:bold;color:#7c6af7}
.cmsg.mine .cmsg-nick{color:#ffd166}
.cmsg-time{font-size:10px;color:#444}
.cmsg-text{font-size:13px;color:#ccc;word-break:break-word}
#chat-row{display:flex;gap:8px}
#chat-inp{flex:1;padding:9px 12px;border-radius:9px;border:1px solid #444;background:#1a1a2e;color:#eee;font-size:13px;outline:none}
#chat-inp:focus{border-color:#7c6af7}
#chat-sbtn{padding:9px 18px;border-radius:9px;border:none;background:#7c6af7;color:#fff;font-size:13px;font-weight:bold;cursor:pointer}
#chat-sbtn:hover{background:#9080ff}
#p-friends{flex-direction:column;gap:10px}
.fsec{background:#1a1a2e;border-radius:12px;border:1px solid #333;padding:14px}
.fsec h3{font-size:11px;color:#555;text-transform:uppercase;letter-spacing:.06em;margin-bottom:10px}
.finp-row{display:flex;gap:8px;margin-bottom:8px}
.finp-row input{flex:1;padding:8px 12px;border-radius:8px;border:1px solid #444;background:#111128;color:#eee;font-size:13px;outline:none}
.finp-row input:focus{border-color:#7c6af7}
.finp-row button{padding:8px 14px;border-radius:8px;border:none;background:#7c6af7;color:#fff;font-size:13px;cursor:pointer;white-space:nowrap}
.finp-row button:hover{background:#9080ff}
.friend-row{background:#111128;border:1px solid #2a2a3e;border-radius:8px;padding:9px 12px;display:flex;align-items:center;gap:10px;margin-bottom:5px}
.friend-nick{flex:1;font-size:13px;font-weight:bold;color:#ddd}
.friend-score{font-size:11px;color:#666}
.friend-btn{padding:4px 10px;border-radius:6px;border:1px solid #444;background:transparent;color:#ffd166;font-size:11px;cursor:pointer}
.friend-btn:hover{background:rgba(240,165,0,.12);border-color:#ffd166}
.friend-btn.red{color:#e74c3c}
.friend-btn.red:hover{background:rgba(231,76,60,.12);border-color:#e74c3c}
.req-row{background:#111128;border:1px solid rgba(124,106,247,.3);border-radius:8px;padding:9px 12px;display:flex;align-items:center;gap:8px;margin-bottom:5px}
.req-nick{flex:1;font-size:13px;color:#ddd}
.req-btn{padding:4px 10px;border-radius:6px;border:none;font-size:11px;cursor:pointer;font-weight:bold}
.req-btn.acc{background:#27ae60;color:#fff}
.req-btn.dec{background:#c0392b;color:#fff;margin-left:4px}
.transfer-section{margin-top:8px}
.transfer-row{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.transfer-row select{flex:1;min-width:100px;padding:8px 10px;border-radius:8px;border:1px solid #444;background:#111128;color:#eee;font-size:13px;outline:none}
.transfer-row input{width:110px;padding:8px 10px;border-radius:8px;border:1px solid #444;background:#111128;color:#eee;font-size:13px;outline:none}
.transfer-row button{padding:8px 14px;border-radius:8px;border:none;background:#27ae60;color:#fff;font-size:13px;cursor:pointer;font-weight:bold}
.transfer-row button:hover{background:#2ecc71}
#p-prestige{justify-content:center}
#pcard{background:#1a1a2e;border-radius:14px;border:1px solid #333;padding:26px;max-width:440px;width:100%;text-align:center}
#p-lvl{display:inline-block;background:rgba(240,165,0,.15);border:1px solid rgba(240,165,0,.3);border-radius:7px;padding:3px 14px;font-size:13px;color:#ffd166;margin-bottom:12px}
#pcard h2{font-size:20px;color:#ffd166;margin-bottom:10px}
#p-txt{font-size:13px;color:#888;line-height:1.7;margin-bottom:12px}
#p-mult{font-size:17px;color:#7c6af7;font-weight:bold;margin-bottom:4px}
#p-req{font-size:13px;color:#777;margin-bottom:16px}
#p-btn{padding:11px 30px;border-radius:9px;border:none;background:#f0a500;color:#fff;font-size:14px;font-weight:bold;cursor:pointer}
#p-btn:hover:not([disabled]){background:#ffc300}
#p-btn[disabled]{opacity:.35;cursor:not-allowed}
#p-lead{flex-direction:column;gap:6px}
.lrow{background:#1a1a2e;border:1px solid #2a2a3e;border-radius:9px;padding:10px 14px;display:flex;align-items:center;gap:10px}
.lrow.me{border-color:rgba(240,165,0,.4);background:rgba(240,165,0,.04)}
.lpos{font-size:15px;width:30px;text-align:center;color:#666;flex-shrink:0;font-weight:bold}
.lname{flex:1;font-size:13px;font-weight:bold;color:#ddd}
.lscore{font-size:13px;color:#ffd166;font-weight:bold}
.lcps{font-size:11px;color:#555}
#p-stats{grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:8px}
.sc{background:#1a1a2e;border-radius:10px;border:1px solid #2a2a3e;padding:12px}
.sl{font-size:10px;color:#555;margin-bottom:3px;text-transform:uppercase;letter-spacing:.04em}
.sv{font-size:19px;font-weight:bold;color:#eee}
.sv.g{color:#ffd166}
#toast{position:fixed;bottom:16px;right:16px;background:#7c6af7;color:#fff;padding:9px 16px;border-radius:9px;font-size:13px;font-weight:bold;opacity:0;pointer-events:none;transition:opacity .3s,transform .3s;transform:translateY(8px);z-index:9999}
#toast.on{opacity:1;transform:translateY(0)}
@media(max-width:580px){#p-click,#p-roul{grid-template-columns:1fr!important}}
</style>
</head>
<body>
<div id="root">
<div id="auth-screen">
  <div class="auth-card">
    <div class="auth-title">$$$ КЛИКЕР</div>
    <div class="auth-sub">Регистрируйся и играй — прогресс сохраняется</div>
    <div class="auth-tabs">
      <button class="atab on" id="atab-in" onclick="amode('in')">Войти</button>
      <button class="atab" id="atab-reg" onclick="amode('reg')">Регистрация</button>
    </div>
    <input class="finp" id="a-login" placeholder="Логин" autocomplete="off">
    <input class="finp" id="a-pass" type="password" placeholder="Пароль" autocomplete="off">
    <div id="a-nick-row" style="display:none"><input class="finp" id="a-nick" placeholder="Никнейм в игре"></div>
    <button class="fbtn" id="auth-btn" onclick="doAuth()">Войти</button>
    <div class="ferr" id="a-err"></div>
  </div>
</div>
<div id="game" style="display:none">
  <div id="hdr">
    <div><div id="coins-big">0 монет</div><div id="cps-line">0/сек | +1/клик</div></div>
    <div class="hbtns">
      <span id="hdr-user">Игрок</span><span class="sdot" id="sdot"></span>
      <button class="hbtn" onclick="saveGame()">Сохранить</button>
      <button class="hbtn red" onclick="doLogout()">Выйти</button>
    </div>
  </div>
  <div id="tabs">
    <button class="tab on" onclick="goTab('click')">Кликер</button>
    <button class="tab" onclick="goTab('roul')">Рулетка</button>
    <button class="tab" onclick="goTab('chat')">Чат</button>
    <button class="tab" onclick="goTab('friends')">Друзья</button>
    <button class="tab" onclick="goTab('prestige')">Престиж</button>
    <button class="tab" onclick="goTab('lead')">Топ</button>
    <button class="tab" onclick="goTab('stats')">Стата</button>
  </div>

  <div id="p-click" class="panel" style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
    <div id="click-left">
      <div style="font-size:11px;color:#555;text-transform:uppercase;letter-spacing:.06em">Нажимай!</div>
      <button id="coin-btn" onclick="doClick(event)">$$$</button>
      <div id="ptbox"></div>
      <div id="cpow">+1 за клик</div>
    </div>
    <div id="upg-wrap"><h3>Улучшения</h3><div id="upg-list"></div></div>
  </div>

  <div id="p-roul" class="panel" style="grid-template-columns:auto 1fr;gap:10px;align-items:start">
    <div id="wheel-box">
      <canvas id="rcanvas" width="210" height="210"></canvas>
      <div id="wptr"></div>
    </div>
    <div id="roul-card">
      <div>
        <div class="rlbl">Ставка</div>
        <div class="chips">
          <span class="chip" onclick="setBet(10,this)">10</span>
          <span class="chip" onclick="setBet(50,this)">50</span>
          <span class="chip" onclick="setBet(100,this)">100</span>
          <span class="chip" onclick="setBet(500,this)">500</span>
          <span class="chip" onclick="setBet(1000,this)">1K</span>
          <span class="chip" onclick="setBetH()">1/2</span>
          <span class="chip" onclick="setBetM()">Все</span>
        </div>
        <input id="bet-in" type="number" value="10" min="1">
      </div>
      <div>
        <div class="rlbl">Цвет</div>
        <div class="cbrow">
          <div class="cbtn" id="cb-red" onclick="pickCol('red')">КРАСНОЕ<br><small>x2</small></div>
          <div class="cbtn" id="cb-black" onclick="pickCol('black')">ЧЕРНОЕ<br><small>x2</small></div>
          <div class="cbtn" id="cb-green" onclick="pickCol('green')">ЗЕЛЕНОЕ<br><small>x5</small></div>
        </div>
      </div>
      <button id="spin-btn" onclick="spinW()">КРУТИТЬ!</button>
      <div id="r-res">Выбери цвет и ставку!</div>
      <div><div class="rlbl" style="margin-bottom:4px">История</div><div id="r-hist"></div></div>
    </div>
  </div>

  <div id="p-chat" class="panel" style="flex-direction:column;gap:8px">
    <div id="chat-status">Загрузка...</div>
    <div id="chat-box"></div>
    <div id="chat-row">
      <input id="chat-inp" placeholder="Сообщение... (Enter)" onkeydown="if(event.key==='Enter')sendMsg()">
      <button id="chat-sbtn" onclick="sendMsg()">Отправить</button>
    </div>
  </div>

  <div id="p-friends" class="panel" style="flex-direction:column;gap:10px">
    <div class="fsec">
      <h3>Входящие заявки</h3>
      <div id="friend-reqs"><div style="color:#555;font-size:13px">Нет заявок</div></div>
    </div>
    <div class="fsec">
      <h3>Добавить друга</h3>
      <div class="finp-row">
        <input id="add-login" placeholder="Логин игрока">
        <button onclick="sendFriendReq()">Добавить</button>
      </div>
    </div>
    <div class="fsec">
      <h3>Мои друзья</h3>
      <div id="friend-list"><div style="color:#555;font-size:13px">Пока нет друзей</div></div>
      <div class="transfer-section">
        <div style="font-size:11px;color:#555;text-transform:uppercase;letter-spacing:.06em;margin-bottom:8px;margin-top:12px">Перевести монеты другу</div>
        <div class="transfer-row">
          <select id="transfer-to"><option value="">-- выбери друга --</option></select>
          <input id="transfer-amt" type="number" min="1" placeholder="Сколько">
          <button onclick="doTransfer()">Перевести</button>
        </div>
      </div>
    </div>
  </div>

  <div id="p-prestige" class="panel" style="justify-content:center">
    <div id="pcard">
      <div id="p-lvl">Престиж: 0</div>
      <h2>Престиж</h2>
      <div id="p-txt">Сбросить монеты и апгрейды, получить постоянный множитель.<br><br>Каждый уровень = +25% к заработку навсегда.</div>
      <div id="p-mult" style="margin-top:12px">Бонус: x1.00</div>
      <div id="p-req" style="margin-bottom:16px;margin-top:5px">Нужно: 1,000,000 монет</div>
      <button id="p-btn" onclick="doPrestige()" disabled>Выполнить Престиж</button>
    </div>
  </div>

  <div id="p-lead" class="panel" style="flex-direction:column;gap:6px">
    <div style="font-size:11px;color:#555;text-transform:uppercase;letter-spacing:.06em">Топ игроков</div>
    <div id="lead-wrap"><div style="color:#555;padding:20px;text-align:center">Загрузка...</div></div>
  </div>

  <div id="p-stats" class="panel" style="grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:8px">
    <div class="sc"><div class="sl">Монет сейчас</div><div class="sv g" id="sv0">0</div></div>
    <div class="sc"><div class="sl">Всего заработано</div><div class="sv" id="sv1">0</div></div>
    <div class="sc"><div class="sl">Монет/сек</div><div class="sv" id="sv2">0</div></div>
    <div class="sc"><div class="sl">Кликов</div><div class="sv" id="sv3">0</div></div>
    <div class="sc"><div class="sl">Сила клика</div><div class="sv" id="sv4">0</div></div>
    <div class="sc"><div class="sl">Апгрейдов</div><div class="sv" id="sv5">0</div></div>
    <div class="sc"><div class="sl">Победы рулетки</div><div class="sv" id="sv6">0</div></div>
    <div class="sc"><div class="sl">Поражения рулетки</div><div class="sv" id="sv7">0</div></div>
    <div class="sc"><div class="sl">Лучший выигрыш</div><div class="sv" id="sv8">0</div></div>
    <div class="sc"><div class="sl">Престиж</div><div class="sv" id="sv9">0</div></div>
  </div>
</div>
</div>
<div id="toast"></div>

<script>
var API = '';
var S = {coins:0,totalEarned:0,clicks:0,clickPower:1,autoCPS:0,prestigeLevel:0,prestigeMult:1,totalUpgrades:0,rWins:0,rLosses:0,rBest:0,greenWins:0};
var UPGRADES = [
  {id:'cursor', sym:'+1',name:'Курсор',  desc:'+1 к клику',   c0:15,    tp:'click',pw:1,   mx:50,n:0},
  {id:'glove',  sym:'+5',name:'Перчатка',desc:'+5 к клику',   c0:80,    tp:'click',pw:5,   mx:40,n:0},
  {id:'hammer', sym:'H', name:'Молот',   desc:'+25 к клику',  c0:500,   tp:'click',pw:25,  mx:30,n:0},
  {id:'magic',  sym:'*', name:'Магия',   desc:'+100 к клику', c0:3000,  tp:'click',pw:100, mx:20,n:0},
  {id:'thunder',sym:'!!',name:'Молния',  desc:'+500 к клику', c0:20000, tp:'click',pw:500, mx:15,n:0},
  {id:'mine',   sym:'M', name:'Шахта',   desc:'+2/сек',       c0:100,   tp:'auto', pw:2,   mx:50,n:0},
  {id:'farm',   sym:'F', name:'Ферма',   desc:'+8/сек',       c0:400,   tp:'auto', pw:8,   mx:40,n:0},
  {id:'factory',sym:'FF',name:'Фабрика', desc:'+30/сек',      c0:2000,  tp:'auto', pw:30,  mx:30,n:0},
  {id:'bank',   sym:'$', name:'Банк',    desc:'+120/сек',     c0:10000, tp:'auto', pw:120, mx:25,n:0},
  {id:'casino', sym:'~', name:'Казино',  desc:'+500/сек',     c0:50000, tp:'auto', pw:500, mx:20,n:0},
  {id:'rocket', sym:'^', name:'Ракета',  desc:'+2000/сек',    c0:200000,tp:'auto', pw:2000,mx:15,n:0},
  {id:'quantum',sym:'Q', name:'Квантум', desc:'+8000/сек',    c0:1000000,tp:'auto',pw:8000,mx:10,n:0},
];
var curUser=null,curTab='click',loopsOn=false;

function fmt(n){n=Math.floor(n);if(n>=1e12)return(n/1e12).toFixed(2)+'T';if(n>=1e9)return(n/1e9).toFixed(2)+'B';if(n>=1e6)return(n/1e6).toFixed(2)+'M';if(n>=1e3)return(n/1e3).toFixed(1)+'K';return String(n);}
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function upgCost(u){return Math.floor(u.c0*Math.pow(1.18,u.n));}
function recalc(){var cp=1,cps=0;for(var i=0;i<UPGRADES.length;i++){if(UPGRADES[i].tp==='click')cp+=UPGRADES[i].pw*UPGRADES[i].n;else cps+=UPGRADES[i].pw*UPGRADES[i].n;}S.clickPower=Math.round(cp*S.prestigeMult);S.autoCPS=cps*S.prestigeMult;}
var toastT=null;
function toast(m,c){var t=document.getElementById('toast');t.textContent=m;t.style.background=c||'#7c6af7';t.className='on';clearTimeout(toastT);toastT=setTimeout(function(){t.className='';},2800);}
function flashDot(){var d=document.getElementById('sdot');d.className='sdot on';setTimeout(function(){d.className='sdot';},1500);}

async function api(path,body){
  var opts={headers:{'Content-Type':'application/json'}};
  if(body){opts.method='POST';opts.body=JSON.stringify(body);}
  var r=await fetch(API+path,opts);
  var j=await r.json();
  if(!r.ok)throw new Error(j.detail||'Ошибка сервера');
  return j;
}

// AUTH
var authIsReg=false;
function amode(m){authIsReg=m==='reg';document.getElementById('atab-in').className='atab'+(m==='in'?' on':'');document.getElementById('atab-reg').className='atab'+(m==='reg'?' on':'');document.getElementById('auth-btn').textContent=m==='in'?'Войти':'Зарегистрироваться';document.getElementById('a-nick-row').style.display=m==='reg'?'block':'none';document.getElementById('a-err').textContent='';}

async function doAuth(){
  var login=document.getElementById('a-login').value.trim().toLowerCase();
  var pass=document.getElementById('a-pass').value;
  var err=document.getElementById('a-err'),btn=document.getElementById('auth-btn');
  err.textContent='';
  if(!login||login.length<3){err.textContent='Логин: мин. 3 символа';return;}
  if(!pass||pass.length<3){err.textContent='Пароль: мин. 3 символа';return;}
  btn.disabled=true;btn.textContent='Загрузка...';
  try{
    var data;
    if(authIsReg){var nick=document.getElementById('a-nick').value.trim();if(!nick||nick.length<2){err.textContent='Никнейм: мин. 2 символа';return;}data=await api('/api/register',{login:login,password:pass,nick:nick});}
    else{data=await api('/api/login',{login:login,password:pass});}
    curUser={login:data.login,nick:data.nick,passhash:data.passhash};
    if(data.game_data&&Object.keys(data.game_data).length)loadGD(data.game_data);
    recalc();startGame();
  }catch(e){err.textContent=e.message;}
  finally{btn.disabled=false;btn.textContent=authIsReg?'Зарегистрироваться':'Войти';}
}

function loadGD(d){S.coins=Number(d.coins)||0;S.totalEarned=Number(d.totalEarned)||0;S.clicks=Number(d.clicks)||0;S.prestigeLevel=Number(d.prestigeLevel)||0;S.prestigeMult=Number(d.prestigeMult)||1;S.totalUpgrades=Number(d.totalUpgrades)||0;S.rWins=Number(d.rWins)||0;S.rLosses=Number(d.rLosses)||0;S.rBest=Number(d.rBest)||0;S.greenWins=Number(d.greenWins)||0;if(d.upg){for(var i=0;i<UPGRADES.length;i++){var v=d.upg[UPGRADES[i].id];if(v!==undefined)UPGRADES[i].n=Number(v)||0;}}}
function getGD(){var gd={};for(var k in S)gd[k]=S[k];gd.upg={};for(var i=0;i<UPGRADES.length;i++)gd.upg[UPGRADES[i].id]=UPGRADES[i].n;return gd;}

async function saveGame(manual){
  if(!curUser)return;
  try{await api('/api/save',{login:curUser.login,passhash:curUser.passhash,game_data:getGD()});flashDot();if(manual)toast('Сохранено!','#27ae60');}
  catch(e){if(manual)toast('Ошибка сохранения','#e74c3c');}
}
function doLogout(){saveGame(false);curUser=null;S={coins:0,totalEarned:0,clicks:0,clickPower:1,autoCPS:0,prestigeLevel:0,prestigeMult:1,totalUpgrades:0,rWins:0,rLosses:0,rBest:0,greenWins:0};for(var i=0;i<UPGRADES.length;i++)UPGRADES[i].n=0;document.getElementById('game').style.display='none';document.getElementById('auth-screen').style.display='flex';document.getElementById('a-pass').value='';}

function startGame(){document.getElementById('auth-screen').style.display='none';document.getElementById('game').style.display='block';document.getElementById('hdr-user').textContent=curUser.nick;updateHdr();buildUpgrades();goTab('click');if(!loopsOn){loopsOn=true;setInterval(tick,50);setInterval(function(){if(curUser)saveGame(false);},20000);setInterval(function(){if(curTab==='chat')loadChat();if(curTab==='friends')loadFriends();},4000);}}

function goTab(name){
  curTab=name;
  var names=['click','roul','chat','friends','prestige','lead','stats'];
  var tabs=document.querySelectorAll('.tab');
  for(var i=0;i<tabs.length;i++)tabs[i].className='tab'+(names[i]===name?' on':'');
  var panels=document.querySelectorAll('.panel');
  for(var j=0;j<panels.length;j++)panels[j].style.display='none';
  var el=document.getElementById('p-'+name);if(!el)return;
  if(name==='click')el.style.display='grid';
  else if(name==='roul'){el.style.display='grid';drawWheel(wA);}
  else if(name==='chat'){el.style.display='flex';loadChat();}
  else if(name==='friends'){el.style.display='flex';loadFriends();}
  else if(name==='prestige'){el.style.display='flex';updatePrestigeUI();}
  else if(name==='lead'){el.style.display='flex';loadLead();}
  else if(name==='stats'){el.style.display='grid';updateStats();}
}

function updateHdr(){document.getElementById('coins-big').textContent=fmt(S.coins)+' монет';document.getElementById('cps-line').textContent=fmt(S.autoCPS)+'/сек  |  +'+fmt(S.clickPower)+'/клик';document.getElementById('cpow').textContent='+'+fmt(S.clickPower)+' за клик';}

// CLICK
function doClick(ev){S.coins+=S.clickPower;S.totalEarned+=S.clickPower;S.clicks++;var box=document.getElementById('ptbox');var p=document.createElement('div');p.className='pt';p.textContent='+'+fmt(S.clickPower);p.style.left=(15+Math.random()*60)+'px';p.style.top='-10px';box.appendChild(p);setTimeout(function(){if(p.parentNode)p.parentNode.removeChild(p);},900);updateHdr();updateUpgrades();}

// UPGRADES — строим один раз, потом только обновляем
function buildUpgrades(){
  var list=document.getElementById('upg-list');
  list.innerHTML='';
  for(var i=0;i<UPGRADES.length;i++){
    var u=UPGRADES[i];
    var row=document.createElement('div');
    row.className='uc';
    row.id='urow-'+i;
    var sym=document.createElement('div');sym.className='usym';sym.textContent=u.sym;
    var inf=document.createElement('div');inf.className='uinf';
    inf.innerHTML='<div class="unam">'+esc(u.name)+'</div><div class="udsc">'+esc(u.desc)+'</div>';
    var cnt=document.createElement('div');cnt.className='ucnt';cnt.id='ucnt-'+i;cnt.textContent='x0';
    var btn=document.createElement('button');
    btn.className='ubuy cant';btn.id='ubuy-'+i;btn.disabled=true;
    btn.textContent=fmt(u.c0)+' монет';
    (function(idx){btn.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();buyUpg(idx);});})(i);
    row.appendChild(sym);row.appendChild(inf);row.appendChild(cnt);row.appendChild(btn);
    list.appendChild(row);
  }
  updateUpgrades();
}

// Только обновляем классы и текст — кнопки НЕ пересоздаём
function updateUpgrades(){
  for(var i=0;i<UPGRADES.length;i++){
    var u=UPGRADES[i];
    var c=upgCost(u);
    var canBuy=(S.coins>=c)&&(u.n<u.mx);
    var maxed=u.n>=u.mx;
    var row=document.getElementById('urow-'+i);
    var cnt=document.getElementById('ucnt-'+i);
    var btn=document.getElementById('ubuy-'+i);
    if(!row)continue;
    row.className='uc'+(canBuy?' yes':'');
    if(cnt)cnt.textContent='x'+u.n;
    if(btn){
      if(maxed){btn.textContent='МАКС';btn.className='umx';btn.disabled=true;}
      else{btn.textContent=fmt(c)+' монет';btn.className='ubuy'+(canBuy?'':' cant');btn.disabled=!canBuy;}
    }
  }
}

function buyUpg(idx){
  var u=UPGRADES[idx];
  if(!u||u.n>=u.mx)return;
  var c=upgCost(u);
  if(S.coins<c){toast('Нужно '+fmt(c)+' монет','#e74c3c');return;}
  S.coins=S.coins-c;
  u.n=u.n+1;
  S.totalUpgrades=S.totalUpgrades+1;
  recalc();updateHdr();updateUpgrades();
  toast('Куплено: '+u.name+' (x'+u.n+')');
}

// PRESTIGE
var PNEED=1000000;
function updatePrestigeUI(){document.getElementById('p-lvl').textContent='Престиж: '+S.prestigeLevel;document.getElementById('p-mult').textContent='Бонус: x'+S.prestigeMult.toFixed(2);var ok=S.coins>=PNEED;document.getElementById('p-req').textContent=ok?'Готово к престижу!':'Нужно '+fmt(PNEED)+' монет (есть '+fmt(S.coins)+')';document.getElementById('p-btn').disabled=!ok;}
function doPrestige(){if(S.coins<PNEED)return;var nm=(1+(S.prestigeLevel+1)*0.25).toFixed(2);if(!confirm('Сделать Престиж?\n\nПотеряешь монеты и апгрейды, получишь бонус x'+nm+' навсегда!'))return;S.prestigeLevel++;S.prestigeMult=1+S.prestigeLevel*0.25;S.coins=0;S.totalEarned=0;for(var i=0;i<UPGRADES.length;i++)UPGRADES[i].n=0;recalc();updateHdr();updateUpgrades();updatePrestigeUI();toast('Престиж x'+S.prestigeLevel+'! Бонус x'+S.prestigeMult.toFixed(2));}

// ROULETTE
var SEGS=[{c:'#c0392b',l:'R'},{c:'#2c2c2c',l:'B'},{c:'#c0392b',l:'R'},{c:'#2c2c2c',l:'B'},{c:'#27ae60',l:'G'},{c:'#c0392b',l:'R'},{c:'#2c2c2c',l:'B'},{c:'#c0392b',l:'R'},{c:'#2c2c2c',l:'B'},{c:'#c0392b',l:'R'},{c:'#2c2c2c',l:'B'},{c:'#c0392b',l:'R'},{c:'#2c2c2c',l:'B'},{c:'#27ae60',l:'G'},{c:'#2c2c2c',l:'B'},{c:'#c0392b',l:'R'}];
var SN=SEGS.length,SA=Math.PI*2/SN,wA=0,spinning=false,pickedCol=null;
function drawWheel(a){var cv=document.getElementById('rcanvas');if(!cv)return;var ctx=cv.getContext('2d'),cx=105,cy=105,r=100;ctx.clearRect(0,0,210,210);for(var i=0;i<SN;i++){var s=a+i*SA-Math.PI/2,e=s+SA;ctx.beginPath();ctx.moveTo(cx,cy);ctx.arc(cx,cy,r,s,e);ctx.closePath();ctx.fillStyle=SEGS[i].c;ctx.fill();ctx.strokeStyle='#0d0d1a';ctx.lineWidth=1.5;ctx.stroke();var mid=s+SA/2;ctx.save();ctx.translate(cx+Math.cos(mid)*r*0.68,cy+Math.sin(mid)*r*0.68);ctx.fillStyle='#fff';ctx.font='bold 9px Arial';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(SEGS[i].l,0,0);ctx.restore();}ctx.beginPath();ctx.arc(cx,cy,14,0,Math.PI*2);ctx.fillStyle='#f0a500';ctx.fill();ctx.strokeStyle='#c8860a';ctx.lineWidth=2;ctx.stroke();}
function pickCol(c){pickedCol=c;document.getElementById('cb-red').className='cbtn'+(c==='red'?' on':'');document.getElementById('cb-black').className='cbtn'+(c==='black'?' on':'');document.getElementById('cb-green').className='cbtn'+(c==='green'?' on':'');if(c!=='black')document.getElementById('cb-black').style.borderColor='#555';}
function setBet(v,el){document.getElementById('bet-in').value=v;var ch=document.querySelectorAll('.chip');for(var i=0;i<ch.length;i++)ch[i].className='chip';if(el)el.className='chip on';}
function setBetH(){document.getElementById('bet-in').value=Math.max(1,Math.floor(S.coins/2));}
function setBetM(){document.getElementById('bet-in').value=Math.floor(S.coins);}
function getRouletteResult(a){var norm=((-a%(Math.PI*2))+(Math.PI*2))%(Math.PI*2);var idx=Math.floor(((norm+Math.PI/2)%(Math.PI*2))/SA);var seg=SEGS[((SN-idx)%SN)];return seg.l==='R'?'red':seg.l==='B'?'black':'green';}
function addDot(color){var h=document.getElementById('r-hist');var cm={red:'#c0392b',black:'#555',green:'#27ae60'},lm={red:'R',black:'B',green:'G'};var d=document.createElement('div');d.className='hdot';d.style.background=cm[color];d.textContent=lm[color];h.insertBefore(d,h.firstChild);if(h.children.length>24)h.removeChild(h.lastChild);}
function spinW(){if(spinning)return;if(!pickedCol){document.getElementById('r-res').textContent='Сначала выбери цвет!';return;}var bet=parseInt(document.getElementById('bet-in').value)||0;if(bet<1){document.getElementById('r-res').textContent='Укажи ставку!';return;}if(S.coins<bet){document.getElementById('r-res').textContent='Мало монет! Есть: '+fmt(S.coins);return;}S.coins-=bet;spinning=true;document.getElementById('spin-btn').disabled=true;document.getElementById('r-res').textContent='Крутится...';var tgt=wA+(6+Math.random()*4)*Math.PI*2+Math.random()*Math.PI*2;var dur=3200,t0=performance.now(),startA=wA;function step(now){var t=Math.min((now-t0)/dur,1),e=1-Math.pow(1-t,4);wA=startA+(tgt-startA)*e;drawWheel(wA);if(t<1){requestAnimationFrame(step);return;}wA=tgt;drawWheel(wA);spinning=false;document.getElementById('spin-btn').disabled=false;var res=getRouletteResult(wA);var nm={red:'КРАСНОЕ',black:'ЧЕРНОЕ',green:'ЗЕЛЕНОЕ'};var mult=res==='green'?5:2;addDot(res);if(res===pickedCol){var win=bet*mult;S.coins+=win;S.totalEarned+=win;S.rWins++;if(res==='green')S.greenWins++;if(win-bet>S.rBest)S.rBest=win-bet;document.getElementById('r-res').innerHTML=nm[res]+' — <span class="rwin">+'+fmt(win-bet)+' монет!</span>';}else{S.rLosses++;document.getElementById('r-res').innerHTML=nm[res]+' — <span class="rlose">Проиграл -'+fmt(bet)+'</span>';}updateHdr();updateUpgrades();}requestAnimationFrame(step);}

// CHAT
var lastChatLen=-1;
async function loadChat(){try{var msgs=await api('/api/chat');if(msgs.length===lastChatLen)return;lastChatLen=msgs.length;var box=document.getElementById('chat-box');var atBot=(box.scrollHeight-box.scrollTop-box.clientHeight)<80;box.innerHTML='';var now=Date.now();for(var i=0;i<msgs.length;i++){var m=msgs[i];var mine=curUser&&m.nick===curUser.nick;var ago=Math.floor((now-m.ts)/1000);var agoStr=ago<60?ago+'с':Math.floor(ago/60)+'м';var div=document.createElement('div');div.className='cmsg'+(mine?' mine':'');var top=document.createElement('div');top.className='cmsg-top';top.innerHTML='<span class="cmsg-nick">'+esc(m.nick)+'</span><span class="cmsg-time">'+agoStr+' назад</span>';var txt=document.createElement('div');txt.className='cmsg-text';txt.textContent=m.text;div.appendChild(top);div.appendChild(txt);box.appendChild(div);}if(atBot||msgs.length<=5)box.scrollTop=box.scrollHeight;document.getElementById('chat-status').textContent='Чат всех игроков | '+msgs.length+' сообщений';}catch(e){document.getElementById('chat-status').textContent='Чат недоступен';}}
async function sendMsg(){if(!curUser)return;var inp=document.getElementById('chat-inp');var text=inp.value.trim();if(!text)return;inp.value='';try{await api('/api/chat',{login:curUser.login,passhash:curUser.passhash,message:text});lastChatLen=-1;await loadChat();}catch(e){toast('Ошибка отправки','#e74c3c');}}

// FRIENDS
async function loadFriends(){
  try{
    var data=await api('/api/friends?login='+encodeURIComponent(curUser.login)+'&passhash='+encodeURIComponent(curUser.passhash));
    // Requests
    var reqBox=document.getElementById('friend-reqs');
    if(data.requests&&data.requests.length){
      reqBox.innerHTML='';
      for(var i=0;i<data.requests.length;i++){
        var r=data.requests[i];
        var row=document.createElement('div');row.className='req-row';
        row.innerHTML='<span class="req-nick">'+esc(r.nick)+' ('+esc(r.login)+')</span>'
          +'<button class="req-btn acc" onclick="answerReq(\''+esc(r.login)+'\',true)">Принять</button>'
          +'<button class="req-btn dec" onclick="answerReq(\''+esc(r.login)+'\',false)">Отклонить</button>';
        reqBox.appendChild(row);
      }
    } else {
      reqBox.innerHTML='<div style="color:#555;font-size:13px">Нет заявок</div>';
    }
    // Friends list
    var fBox=document.getElementById('friend-list');
    var sel=document.getElementById('transfer-to');
    var prevSel=sel.value;
    sel.innerHTML='<option value="">-- выбери друга --</option>';
    if(data.friends&&data.friends.length){
      fBox.innerHTML='';
      for(var j=0;j<data.friends.length;j++){
        var f=data.friends[j];
        var frow=document.createElement('div');frow.className='friend-row';
        frow.innerHTML='<div><div class="friend-nick">'+esc(f.nick)+'</div><div class="friend-score">'+fmt(f.earned)+' монет | '+fmt(f.cps)+'/сек</div></div>'
          +'<button class="friend-btn red" onclick="removeFriend(\''+esc(f.login)+'\')">Удалить</button>';
        fBox.appendChild(frow);
        var opt=document.createElement('option');opt.value=f.login;opt.textContent=f.nick;sel.appendChild(opt);
      }
      if(prevSel)sel.value=prevSel;
    } else {
      fBox.innerHTML='<div style="color:#555;font-size:13px">Пока нет друзей</div>';
    }
  }catch(e){}
}

async function sendFriendReq(){
  var login=document.getElementById('add-login').value.trim().toLowerCase();
  if(!login){toast('Введи логин','#e74c3c');return;}
  if(login===curUser.login){toast('Нельзя добавить себя','#e74c3c');return;}
  try{
    await api('/api/friends/add',{login:curUser.login,passhash:curUser.passhash,target_login:login});
    document.getElementById('add-login').value='';
    toast('Заявка отправлена!');
    loadFriends();
  }catch(e){toast(e.message,'#e74c3c');}
}

async function answerReq(fromLogin,accept){
  try{
    await api('/api/friends/answer',{login:curUser.login,passhash:curUser.passhash,from_login:fromLogin,accept:accept});
    toast(accept?'Друг добавлен!':'Заявка отклонена');
    loadFriends();
  }catch(e){toast(e.message,'#e74c3c');}
}

async function removeFriend(friendLogin){
  if(!confirm('Удалить из друзей?'))return;
  try{
    await api('/api/friends/remove',{login:curUser.login,passhash:curUser.passhash,friend_login:friendLogin});
    toast('Удалено из друзей');
    loadFriends();
  }catch(e){toast(e.message,'#e74c3c');}
}

async function doTransfer(){
  var toLogin=document.getElementById('transfer-to').value;
  var amt=parseInt(document.getElementById('transfer-amt').value)||0;
  if(!toLogin){toast('Выбери друга','#e74c3c');return;}
  if(amt<1){toast('Укажи сумму','#e74c3c');return;}
  if(S.coins<amt){toast('Мало монет!','#e74c3c');return;}
  if(!confirm('Перевести '+fmt(amt)+' монет?'))return;
  try{
    var res=await api('/api/friends/transfer',{login:curUser.login,passhash:curUser.passhash,to_login:toLogin,amount:amt});
    S.coins=S.coins-amt;
    updateHdr();updateUpgrades();
    toast('Переведено '+fmt(amt)+' монет!','#27ae60');
    document.getElementById('transfer-amt').value='';
  }catch(e){toast(e.message,'#e74c3c');}
}

// LEADERBOARD
async function loadLead(){var wrap=document.getElementById('lead-wrap');wrap.innerHTML='<div style="color:#555;padding:20px;text-align:center">Загрузка...</div>';try{var rows=await api('/api/leaderboard');wrap.innerHTML='';if(!rows.length){wrap.innerHTML='<div style="color:#555;padding:20px;text-align:center">Пока никого нет</div>';return;}var medals=['1.','2.','3.'];for(var i=0;i<rows.length;i++){var r=rows[i];var mine=curUser&&r.nick===curUser.nick;var row=document.createElement('div');row.className='lrow'+(mine?' me':'');row.innerHTML='<div class="lpos">'+(medals[i]||(i+1)+'.')+'</div><div class="lname">'+(mine?'[ВЫ] ':'')+esc(r.nick)+'</div><div><div class="lscore">'+fmt(r.earned)+' монет</div><div class="lcps">'+fmt(r.cps)+'/сек</div></div>';wrap.appendChild(row);}}catch(e){wrap.innerHTML='<div style="color:#e74c3c;padding:20px;text-align:center">Ошибка</div>';}}

// STATS
function updateStats(){var ids=['sv0','sv1','sv2','sv3','sv4','sv5','sv6','sv7','sv8','sv9'];var vals=[fmt(S.coins),fmt(S.totalEarned),fmt(S.autoCPS),fmt(S.clicks),fmt(S.clickPower),S.totalUpgrades,S.rWins,S.rLosses,fmt(S.rBest),S.prestigeLevel];for(var i=0;i<ids.length;i++){var el=document.getElementById(ids[i]);if(el)el.textContent=vals[i];}}

// TICK — updateUpgrades() только раз в секунду, не каждые 50мс!
var tickCount=0;
function tick(){
  if(!curUser)return;
  if(S.autoCPS>0){var inc=S.autoCPS/20;S.coins+=inc;S.totalEarned+=inc;}
  tickCount++;
  updateHdr();
  if(curTab==='click'&&tickCount%20===0)updateUpgrades();
  if(curTab==='stats')updateStats();
  if(curTab==='prestige')updatePrestigeUI();
}

drawWheel(0);
</script>
</body>
</html>"""

def db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = db()
    conn.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        login TEXT UNIQUE NOT NULL,
        nick TEXT NOT NULL,
        passhash TEXT NOT NULL,
        created INTEGER NOT NULL,
        game_data TEXT DEFAULT '{}'
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS chat (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nick TEXT NOT NULL,
        message TEXT NOT NULL,
        ts INTEGER NOT NULL
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS friends (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        from_login TEXT NOT NULL,
        to_login TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending',
        created INTEGER NOT NULL,
        UNIQUE(from_login, to_login)
    )""")
    conn.commit()
    conn.close()

init_db()

def hash_pass(password: str, login: str) -> str:
    return hashlib.sha256((password + login + "clicker_salt_2024").encode()).hexdigest()

class RegisterData(BaseModel):
    login: str
    password: str
    nick: str

class LoginData(BaseModel):
    login: str
    password: str

class SaveData(BaseModel):
    login: str
    passhash: str
    game_data: dict

class ChatMessage(BaseModel):
    login: str
    passhash: str
    message: str

@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML

@app.post("/api/register")
async def register(data: RegisterData):
    if len(data.login) < 3:
        raise HTTPException(400, "Логин слишком короткий (мин. 3 символа)")
    if len(data.password) < 3:
        raise HTTPException(400, "Пароль слишком короткий (мин. 3 символа)")
    if len(data.nick) < 2:
        raise HTTPException(400, "Никнейм слишком короткий (мин. 2 символа)")
    login = data.login.lower().strip()
    conn = db()
    try:
        if conn.execute("SELECT id FROM users WHERE login=?", (login,)).fetchone():
            raise HTTPException(400, "Такой логин уже занят")
        ph = hash_pass(data.password, login)
        conn.execute("INSERT INTO users (login,nick,passhash,created,game_data) VALUES (?,?,?,?,?)",
                   (login, data.nick.strip(), ph, int(time.time()*1000), "{}"))
        conn.commit()
    finally:
        conn.close()
    return {"ok": True, "nick": data.nick.strip(), "passhash": ph, "login": login, "game_data": {}}

@app.post("/api/login")
async def login_user(data: LoginData):
    login = data.login.lower().strip()
    conn = db()
    try:
        user = conn.execute("SELECT * FROM users WHERE login=?", (login,)).fetchone()
        if not user:
            raise HTTPException(400, "Пользователь не найден")
        if user["passhash"] != hash_pass(data.password, login):
            raise HTTPException(400, "Неверный пароль")
        gd = json.loads(user["game_data"] or "{}")
        result = {"ok": True, "nick": user["nick"], "passhash": user["passhash"], "login": login, "game_data": gd}
    finally:
        conn.close()
    return result

@app.post("/api/save")
async def save_game(data: SaveData):
    login = data.login.lower().strip()
    conn = db()
    try:
        user = conn.execute("SELECT passhash FROM users WHERE login=?", (login,)).fetchone()
        if not user or user["passhash"] != data.passhash:
            raise HTTPException(403, "Ошибка авторизации")
        conn.execute("UPDATE users SET game_data=? WHERE login=?", (json.dumps(data.game_data), login))
        conn.commit()
    finally:
        conn.close()
    return {"ok": True}

@app.get("/api/leaderboard")
async def leaderboard():
    conn = db()
    try:
        rows = conn.execute("SELECT nick, game_data FROM users").fetchall()
        result = []
        for r in rows:
            gd = json.loads(r["game_data"] or "{}")
            earned = gd.get("totalEarned", 0)
            cps = gd.get("autoCPS", 0)
            if earned > 0:
                result.append({"nick": r["nick"], "earned": earned, "cps": cps})
    finally:
        conn.close()
    result.sort(key=lambda x: x["earned"], reverse=True)
    return result[:20]

@app.get("/api/chat")
async def get_chat():
    conn = db()
    try:
        rows = conn.execute("SELECT nick, message, ts FROM chat ORDER BY ts DESC LIMIT 100").fetchall()
        result = [{"nick": r["nick"], "text": r["message"], "ts": r["ts"]} for r in reversed(rows)]
    finally:
        conn.close()
    return result

@app.post("/api/chat")
async def post_chat(data: ChatMessage):
    login = data.login.lower().strip()
    conn = db()
    try:
        user = conn.execute("SELECT nick, passhash FROM users WHERE login=?", (login,)).fetchone()
        if not user or user["passhash"] != data.passhash:
            raise HTTPException(403, "Ошибка авторизации")
        msg = data.message.strip()
        if not msg or len(msg) > 300:
            raise HTTPException(400, "Неверное сообщение")
        conn.execute("INSERT INTO chat (nick, message, ts) VALUES (?,?,?)",
                   (user["nick"], msg, int(time.time()*1000)))
        conn.execute("DELETE FROM chat WHERE id NOT IN (SELECT id FROM chat ORDER BY ts DESC LIMIT 200)")
        conn.commit()
    finally:
        conn.close()
    return {"ok": True}

# ── FRIENDS ──────────────────────────────────────────────────

class FriendAdd(BaseModel):
    login: str
    passhash: str
    target_login: str

class FriendAnswer(BaseModel):
    login: str
    passhash: str
    from_login: str
    accept: bool

class FriendRemove(BaseModel):
    login: str
    passhash: str
    friend_login: str

class TransferData(BaseModel):
    login: str
    passhash: str
    to_login: str
    amount: float

def auth_user(login, passhash, conn):
    u = conn.execute("SELECT * FROM users WHERE login=?", (login,)).fetchone()
    if not u or u["passhash"] != passhash:
        raise HTTPException(403, "Ошибка авторизации")
    return u

@app.get("/api/friends")
async def get_friends(login: str, passhash: str):
    conn = db()
    try:
        u = auth_user(login.lower().strip(), passhash, conn)
        me = login.lower().strip()
        # incoming pending requests
        reqs = conn.execute(
            "SELECT f.from_login, u.nick FROM friends f JOIN users u ON u.login=f.from_login WHERE f.to_login=? AND f.status='pending'",
            (me,)).fetchall()
        requests = [{"login": r["from_login"], "nick": r["nick"]} for r in reqs]
        # accepted friends (either direction)
        rows = conn.execute("""
            SELECT u.login, u.nick, u.game_data FROM friends f
            JOIN users u ON (u.login = CASE WHEN f.from_login=? THEN f.to_login ELSE f.from_login END)
            WHERE (f.from_login=? OR f.to_login=?) AND f.status='accepted'
        """, (me, me, me)).fetchall()
        friends = []
        for r in rows:
            gd = json.loads(r["game_data"] or "{}")
            friends.append({"login": r["login"], "nick": r["nick"],
                            "earned": gd.get("totalEarned", 0), "cps": gd.get("autoCPS", 0)})
    finally:
        conn.close()
    return {"requests": requests, "friends": friends}

@app.post("/api/friends/add")
async def add_friend(data: FriendAdd):
    me = data.login.lower().strip()
    target = data.target_login.lower().strip()
    if me == target:
        raise HTTPException(400, "Нельзя добавить себя")
    conn = db()
    try:
        auth_user(me, data.passhash, conn)
        if not conn.execute("SELECT id FROM users WHERE login=?", (target,)).fetchone():
            raise HTTPException(400, "Игрок не найден")
        # check already friends or pending
        existing = conn.execute(
            "SELECT status FROM friends WHERE (from_login=? AND to_login=?) OR (from_login=? AND to_login=?)",
            (me, target, target, me)).fetchone()
        if existing:
            if existing["status"] == "accepted":
                raise HTTPException(400, "Уже в друзьях")
            raise HTTPException(400, "Заявка уже отправлена")
        conn.execute("INSERT INTO friends (from_login, to_login, status, created) VALUES (?,?,'pending',?)",
                    (me, target, int(time.time()*1000)))
        conn.commit()
    finally:
        conn.close()
    return {"ok": True}

@app.post("/api/friends/answer")
async def answer_friend(data: FriendAnswer):
    me = data.login.lower().strip()
    frm = data.from_login.lower().strip()
    conn = db()
    try:
        auth_user(me, data.passhash, conn)
        req = conn.execute(
            "SELECT id FROM friends WHERE from_login=? AND to_login=? AND status='pending'",
            (frm, me)).fetchone()
        if not req:
            raise HTTPException(400, "Заявка не найдена")
        if data.accept:
            conn.execute("UPDATE friends SET status='accepted' WHERE id=?", (req["id"],))
        else:
            conn.execute("DELETE FROM friends WHERE id=?", (req["id"],))
        conn.commit()
    finally:
        conn.close()
    return {"ok": True}

@app.post("/api/friends/remove")
async def remove_friend(data: FriendRemove):
    me = data.login.lower().strip()
    fr = data.friend_login.lower().strip()
    conn = db()
    try:
        auth_user(me, data.passhash, conn)
        conn.execute(
            "DELETE FROM friends WHERE (from_login=? AND to_login=?) OR (from_login=? AND to_login=?)",
            (me, fr, fr, me))
        conn.commit()
    finally:
        conn.close()
    return {"ok": True}

@app.post("/api/friends/transfer")
async def transfer(data: TransferData):
    me = data.login.lower().strip()
    to = data.to_login.lower().strip()
    amt = int(data.amount)
    if amt < 1:
        raise HTTPException(400, "Минимум 1 монета")
    conn = db()
    try:
        u = auth_user(me, data.passhash, conn)
        # check are friends
        fr = conn.execute(
            "SELECT id FROM friends WHERE ((from_login=? AND to_login=?) OR (from_login=? AND to_login=?)) AND status='accepted'",
            (me, to, to, me)).fetchone()
        if not fr:
            raise HTTPException(400, "Этот игрок не в друзьях")
        # deduct from sender
        gd_me = json.loads(u["game_data"] or "{}")
        coins_me = float(gd_me.get("coins", 0))
        if coins_me < amt:
            raise HTTPException(400, "Недостаточно монет")
        gd_me["coins"] = coins_me - amt
        conn.execute("UPDATE users SET game_data=? WHERE login=?", (json.dumps(gd_me), me))
        # add to receiver
        rec = conn.execute("SELECT game_data FROM users WHERE login=?", (to,)).fetchone()
        if not rec:
            raise HTTPException(400, "Получатель не найден")
        gd_to = json.loads(rec["game_data"] or "{}")
        gd_to["coins"] = float(gd_to.get("coins", 0)) + amt
        conn.execute("UPDATE users SET game_data=? WHERE login=?", (json.dumps(gd_to), to))
        conn.commit()
    finally:
        conn.close()
    return {"ok": True}


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)
