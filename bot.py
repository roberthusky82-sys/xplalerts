{\rtf1\ansi\ansicpg1251\cocoartf2822
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fmodern\fcharset0 Courier;\f1\fmodern\fcharset0 Courier-Oblique;\f2\fnil\fcharset0 Menlo-Regular;
}
{\colortbl;\red255\green255\blue255;\red195\green123\blue90;\red23\green23\blue26;\red174\green176\blue183;
\red103\green107\blue114;\red89\green158\blue96;\red38\green157\blue169;\red71\green149\blue242;\red117\green114\blue185;
\red164\green160\blue78;\red152\green54\blue29;\red78\green112\blue88;}
{\*\expandedcolortbl;;\csgenericrgb\c76471\c48235\c35294;\csgenericrgb\c9020\c9020\c10196;\csgenericrgb\c68235\c69020\c71765;
\csgenericrgb\c40392\c41961\c44706;\csgenericrgb\c34902\c61961\c37647;\csgenericrgb\c14902\c61569\c66275;\csgenericrgb\c27843\c58431\c94902;\csgenericrgb\c45882\c44706\c72549;
\csgenericrgb\c64314\c62745\c30588;\csgenericrgb\c59608\c21176\c11373;\csgenericrgb\c30588\c43922\c34510;}
\paperw11900\paperh16840\margl1440\margr1440\vieww33400\viewh17940\viewkind0
\pard\tx560\tx1120\tx1680\tx2240\tx2800\tx3360\tx3920\tx4480\tx5040\tx5600\tx6160\tx6720\pardirnatural\partightenfactor0

\f0\fs26 \cf2 \cb3 import \cf4 asyncio\
\cf2 import \cf4 web3\
\cf2 from \cf4 web3 \cf2 import \cf4 Web3\
\cf2 import \cf4 telebot\
\cf2 from \cf4 typing \cf2 import \cf4 Set, List\
\cf2 import \cf4 os\
\cf2 from \cf4 concurrent.futures \cf2 import \cf4 ThreadPoolExecutor\
\cf2 from \cf4 functools \cf2 import \cf4 lru_cache\
\
\cf5 # Config\
\cf4 BOT_TOKEN = \cf6 '8151819829:AAFvfBh_1u8PTy9W_o9Bpol5nKiEXdafnus'\
\cf4 CHANNEL_ID = -\cf7 1003110177131\
\cf4 SNIPE_BOT_USERNAME = \cf6 'plasma_sniper_bot'\
\cf4 SEEN_CAS_FILE = \cf6 'seen_cas.txt'\
\cf4 FACTORY_ADDRESS = \cf6 '0x5a96508c1092960da0981cac7fd00217e9cdabec'\cf4 .lower()\
RPC_ENDPOINTS = [\
    \cf6 'https://plasma-mainnet.g.alchemy.com/v2/7l4BIQ5m3S21dVtq3o8-v'\cf4 ,\
    \cf6 'https://rpc.plasma.to'\cf4 ,\
    \cf6 'https://plasma.drpc.org'\cf4 ,\
]\
\
\cf5 # ERC20 ABI\
\cf4 ERC20_ABI = [\
    \{\cf6 "constant"\cf4 : \cf2 True\cf4 , \cf6 "inputs"\cf4 : [], \cf6 "name"\cf4 : \cf6 "symbol"\cf4 , \cf6 "outputs"\cf4 : [\{\cf6 "name"\cf4 : \cf6 ""\cf4 , \cf6 "type"\cf4 : \cf6 "string"\cf4 \}], \cf6 "type"\cf4 : \cf6 "function"\cf4 \},\
    \{\cf6 "constant"\cf4 : \cf2 True\cf4 , \cf6 "inputs"\cf4 : [], \cf6 "name"\cf4 : \cf6 "name"\cf4 , \cf6 "outputs"\cf4 : [\{\cf6 "name"\cf4 : \cf6 ""\cf4 , \cf6 "type"\cf4 : \cf6 "string"\cf4 \}], \cf6 "type"\cf4 : \cf6 "function"\cf4 \},\
    \{\cf6 "constant"\cf4 : \cf2 True\cf4 , \cf6 "inputs"\cf4 : [], \cf6 "name"\cf4 : \cf6 "totalSupply"\cf4 , \cf6 "outputs"\cf4 : [\{\cf6 "name"\cf4 : \cf6 ""\cf4 , \cf6 "type"\cf4 : \cf6 "uint256"\cf4 \}],\
     \cf6 "type"\cf4 : \cf6 "function"\cf4 \},\
    \{\cf6 "constant"\cf4 : \cf2 True\cf4 , \cf6 "inputs"\cf4 : [\{\cf6 "name"\cf4 : \cf6 "_owner"\cf4 , \cf6 "type"\cf4 : \cf6 "address"\cf4 \}], \cf6 "name"\cf4 : \cf6 "balanceOf"\cf4 ,\
     \cf6 "outputs"\cf4 : [\{\cf6 "name"\cf4 : \cf6 "balance"\cf4 , \cf6 "type"\cf4 : \cf6 "uint256"\cf4 \}], \cf6 "type"\cf4 : \cf6 "function"\cf4 \}\
]\
\
\cf5 # Topics without '0x'\
\cf4 TRANSFER_TOPIC = \cf6 'ddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'\
\cf4 ZERO_ADDRESS_PADDED = \cf6 '0000000000000000000000000000000000000000000000000000000000000000'\
\cf4 OWNERSHIP_TRANSFERRED_TOPIC = \cf6 '8be0079c531659141344cd1fd0a4f28419497f9722a3daafe3b4186f6b6457e0'\
\cf4 DEPLOYED_TOPIC = \cf6 'b03c53b28e78a88e31607a27e1fa48234dce28d5d9d9ec7b295aeb02e674a1e1'\
\
\cf2 def \cf8 load_seen_cas\cf4 () -> Set[\cf9 str\cf4 ]:\
    \cf2 if \cf4 os.path.exists(SEEN_CAS_FILE):\
        \cf2 with \cf9 open\cf4 (SEEN_CAS_FILE, \cf6 'r'\cf4 ) \cf2 as \cf4 f:\
            \cf2 return \cf9 set\cf4 (line.strip() \cf2 for \cf4 line \cf2 in \cf4 f \cf2 if \cf4 line.strip())\
    \cf2 return \cf9 set\cf4 ()\
\
\cf2 def \cf8 save_seen_cas\cf4 (seen: Set[\cf9 str\cf4 ]):\
    \cf2 with \cf9 open\cf4 (SEEN_CAS_FILE, \cf6 'w'\cf4 ) \cf2 as \cf4 f:\
        \cf2 for \cf4 ca \cf2 in \cf4 seen:\
            f.write(ca + \cf6 '\cf2 \\n\cf6 '\cf4 )\
\
\cf10 @lru_cache\cf4 (\cf11 maxsize\cf4 =\cf7 1\cf4 )\
\cf2 def \cf8 get_xpl_usd_price\cf4 () -> \cf9 float\cf4 :\
    
\f1\i \cf12 """Placeholder function to fetch XPL to USD price (cached for 5 minutes)"""\
    
\f0\i0 \cf2 return \cf7 1.2675  \cf5 # Kept in case needed later\
\
\cf2 def \cf8 format_number\cf4 (num: \cf9 float\cf4 ) -> \cf9 str\cf4 :\
    
\f1\i \cf12 """Format number to remove trailing .0 for integers, keep decimals otherwise"""\
    
\f0\i0 \cf2 return \cf9 str\cf4 (\cf9 int\cf4 (num)) \cf2 if \cf4 num.is_integer() \cf2 else \cf9 str\cf4 (num)\
\
\cf2 async def \cf8 get_token_info\cf4 (w3: Web3, token_addr: \cf9 str\cf4 , creator: \cf9 str\cf4 ) -> \cf9 dict\cf4 :\
    \cf2 for \cf4 attempt \cf2 in \cf9 range\cf4 (\cf7 3\cf4 ):\
        \cf2 try\cf4 :\
            checksum_addr = Web3.to_checksum_address(token_addr)\
            contract = w3.eth.contract(\cf11 address\cf4 =checksum_addr, \cf11 abi\cf4 =ERC20_ABI)\
            \cf5 # Run contract calls concurrently in thread pool\
            \cf4 symbol_task = asyncio.to_thread(contract.functions.symbol().call)\
            name_task = asyncio.to_thread(contract.functions.name().call)\
            total_supply_task = asyncio.to_thread(contract.functions.totalSupply().call)\
            balance_task = asyncio.to_thread(contract.functions.balanceOf(Web3.to_checksum_address(creator)).call)\
            symbol, name, total_supply, creator_balance = \cf2 await \cf4 asyncio.gather(\
                symbol_task, name_task, total_supply_task, balance_task\
            )\
            creator_percent = (creator_balance / total_supply * \cf7 100\cf4 ) \cf2 if \cf4 total_supply > \cf7 0 \cf2 else \cf7 0\
            \cf9 print\cf4 (\cf6 f"ERC20 confirmed: \cf2 \{\cf4 token_addr\cf2 \}\cf6  (\cf2 \{\cf4 name\cf2 \}\cf6 /\cf2 \{\cf4 symbol\cf2 \}\cf6 )"\cf4 )\
            \cf2 return \cf4 \{\
                \cf6 'symbol'\cf4 : symbol,\
                \cf6 'name'\cf4 : name,\
                \cf6 'creator_percent'\cf4 : \cf9 round\cf4 (creator_percent, \cf7 2\cf4 )\
            \}\
        \cf2 except \cf9 Exception \cf2 as \cf4 e:\
            \cf9 print\cf4 (\cf6 f"get_token_info attempt \cf2 \{\cf4 attempt + \cf7 1\cf2 \}\cf6  failed for \cf2 \{\cf4 token_addr\cf2 \}\cf6 : \cf2 \{\cf4 e\cf2 \}\cf6 "\cf4 )\
            \cf2 if \cf4 attempt < \cf7 2\cf4 :\
                \cf2 await \cf4 asyncio.sleep(\cf7 0.2\cf4 )  \cf5 # Reduced retry delay\
    \cf9 print\cf4 (\cf6 f"Failed to get info for \cf2 \{\cf4 token_addr\cf2 \}\cf6  after retries - assuming not ERC20"\cf4 )\
    \cf2 return None\
\
async def \cf8 get_creator_info\cf4 (w3: Web3, creator: \cf9 str\cf4 , seen_cas: Set[\cf9 str\cf4 ]) -> \cf9 dict\cf4 :\
    \cf2 try\cf4 :\
        nonce = w3.eth.get_transaction_count(creator)\
        balance = w3.eth.get_balance(creator)\
        balance_xpl = Web3.from_wei(balance, \cf6 'ether'\cf4 )\
        deploy_count = \cf9 sum\cf4 (\cf7 1 \cf2 for \cf4 ca \cf2 in \cf4 seen_cas \cf2 if \cf4 creator.lower() \cf2 in \cf4 ca.lower())\
        \cf2 return \cf4 \{\
            \cf6 'nonce'\cf4 : nonce,\
            \cf6 'balance_xpl'\cf4 : \cf9 round\cf4 (\cf9 float\cf4 (balance_xpl), \cf7 6\cf4 ),\
            \cf6 'deploy_count'\cf4 : deploy_count\
        \}\
    \cf2 except \cf9 Exception \cf2 as \cf4 e:\
        \cf9 print\cf4 (\cf6 f"Creator info error for \cf2 \{\cf4 creator\cf2 \}\cf6 : \cf2 \{\cf4 e\cf2 \}\cf6 "\cf4 )\
        \cf2 return \cf4 \{\cf6 'nonce'\cf4 : \cf7 0\cf4 , \cf6 'balance_xpl'\cf4 : \cf7 0\cf4 , \cf6 'deploy_count'\cf4 : \cf7 0\cf4 \}\
\
\cf2 async def \cf8 send_alert\cf4 (bot, token_info: \cf9 dict\cf4 , ca: \cf9 str\cf4 , creator: \cf9 str\cf4 , creator_info: \cf9 dict\cf4 , dev_buy_xpl: \cf9 float\cf4 ):\
    symbol = token_info[\cf6 'symbol'\cf4 ] \cf2 if \cf4 token_info \cf2 else \cf6 'UNKNOWN'\
    \cf4 name = token_info[\cf6 'name'\cf4 ] \cf2 if \cf4 token_info \cf2 else \cf6 'Unknown Token'\
    \cf4 creator_percent = token_info.get(\cf6 'creator_percent'\cf4 , \cf7 0\cf4 ) \cf2 if \cf4 token_info \cf2 else \cf7 0\
\
    \cf5 # Format numbers: truncate decimals for balance_xpl, remove .0 for others\
    \cf4 formatted_balance_xpl = \cf9 str\cf4 (\cf9 int\cf4 (creator_info[\cf6 'balance_xpl'\cf4 ]))  \cf5 # Truncate to integer\
    \cf4 formatted_dev_buy_xpl = format_number(dev_buy_xpl)\
    formatted_deploy_count = \cf9 str\cf4 (creator_info[\cf6 'deploy_count'\cf4 ])\
    formatted_nonce = \cf9 str\cf4 (creator_info[\cf6 'nonce'\cf4 ])\
    formatted_creator_percent = format_number(creator_percent)\
\
    message = \cf6 f"
\f2 \uc0\u55357 \u56376 
\f0  **NEW DEPLOY 
\f2 \uc0\u55357 \u56376 
\f0 **\cf2 \\n\\n\cf6 " \cf4 \\\
              \cf6 f"
\f2 \uc0\u9989 
\f0  **Name: `\cf2 \{\cf4 name\cf2 \}\cf6 `**\cf2 \\n\cf6 " \cf4 \\\
              \cf6 f"
\f2 \uc0\u55356 \u57335 
\f0  **Ticker: `\cf2 \{\cf4 symbol\cf2 \}\cf6 `**\cf2 \\n\cf6 " \cf4 \\\
              \cf6 f"
\f2 \uc0\u55357 \u56524 
\f0  **CA: `\cf2 \{\cf4 ca\cf2 \}\cf6 `**\cf2 \\n\\n\cf6 " \cf4 \\\
              \cf6 f"
\f2 \uc0\u55357 \u56589 
\f0  **\uc0\u1047 \u1072 \u1083 \u1072 \u1091 \u1085 \u1095 \u1077 \u1085 \u1086  \u1087 \u1086 \u1076 \u1086 \u1073 \u1085 \u1086 \u1081  \u1093 \u1091 \u1081 \u1085 \u1080 : `\cf2 \{\cf4 formatted_deploy_count\cf2 \}\cf6 `**\cf2 \\n\cf6 " \cf4 \\\
              \cf6 f"
\f2 \uc0\u55357 \u56496 
\f0  **\uc0\u1041 \u1072 \u1083 \u1080 \u1082  \u1076 \u1077 \u1074 \u1072 : `\cf2 \{\cf4 formatted_balance_xpl\cf2 \}\cf6  XPL`**\cf2 \\n\cf6 " \cf4 \\\
              \cf6 f"
\f2 \uc0\u55357 \u56424 \u8205 \u55357 \u56507 
\f0  **[\uc0\u1044 \u1077 \u1074 ](https://plasmascan.to/address/\cf2 \{\cf4 creator\cf2 \}\cf6 ): `\cf2 \{\cf4 creator\cf2 \}\cf6 `**\cf2 \\n\cf6 " \cf4 \\\
              \cf6 f"
\f2 \uc0\u55357 \u56610 
\f0  **\uc0\u1044 \u1077 \u1087 \u1083 \u1086 \u1081  \u1076 \u1077 \u1074 \u1072 : `\cf2 \{\cf4 formatted_nonce\cf2 \}\cf6 `**\cf2 \\n\cf6 " \cf4 \\\
              \cf6 f"
\f2 \uc0\u55357 \u56487 
\f0  **\uc0\u1057 \u1086 \u1087 \u1083 \u1103  \u1076 \u1077 \u1074 \u1072 : `\cf2 \{\cf4 formatted_creator_percent\cf2 \}\cf6 %`**\cf2 \\n\cf6 " \cf4 \\\
              \cf6 f"
\f2 \uc0\u55358 \u56593 
\f0  **Buy: `\cf2 \{\cf4 formatted_dev_buy_xpl\cf2 \}\cf6  XPL`**\cf2 \\n\\n\cf6 "\
\
    \cf4 markup = telebot.types.InlineKeyboardMarkup()\
    buy_btn = telebot.types.InlineKeyboardButton(\cf11 text\cf4 =\cf6 "
\f2 \uc0\u55357 \u56376 
\f0  FAST BUY 
\f2 \uc0\u55357 \u56376 
\f0 "\cf4 ,\
                                                 \cf11 url\cf4 =\cf6 f"https://t.me/\cf2 \{\cf4 SNIPE_BOT_USERNAME\cf2 \}\cf6 ?start=\cf2 \{\cf4 ca\cf2 \}\cf6 "\cf4 )\
    markup.add(buy_btn)\
\
    \cf2 try\cf4 :\
        bot.send_message(CHANNEL_ID, message, \cf11 parse_mode\cf4 =\cf6 'Markdown'\cf4 , \cf11 reply_markup\cf4 =markup, \cf11 disable_web_page_preview\cf4 =\cf2 True\cf4 )\
        \cf9 print\cf4 (\cf6 f"Alert sent for \cf2 \{\cf4 symbol\cf2 \}\cf6  (\cf2 \{\cf4 ca\cf2 \}\cf6 ) by \cf2 \{\cf4 creator\cf2 \}\cf6 "\cf4 )\
    \cf2 except \cf9 Exception \cf2 as \cf4 e:\
        \cf9 print\cf4 (\cf6 f"Send error: \cf2 \{\cf4 e\cf2 \}\cf6 "\cf4 )\
\
\cf2 async def \cf8 process_tx\cf4 (tx_hash: \cf9 str\cf4 , w3: Web3, seen_cas: Set[\cf9 str\cf4 ], bot):\
    \cf2 try\cf4 :\
        tx = w3.eth.get_transaction(tx_hash)\
        is_creation = tx[\cf6 'to'\cf4 ] \cf2 is None\
        \cf4 to_lower = tx[\cf6 'to'\cf4 ].lower() \cf2 if \cf4 tx[\cf6 'to'\cf4 ] \cf2 else None\
        if not \cf4 (is_creation \cf2 or \cf4 to_lower == FACTORY_ADDRESS):\
            \cf2 return\
        \cf4 receipt = w3.eth.get_transaction_receipt(tx_hash)\
        \cf9 print\cf4 (\
            \cf6 f"Processing deploy tx \cf2 \{\cf4 tx_hash\cf2 \}\cf6  from \cf2 \{\cf4 tx[\cf6 'from'\cf4 ]\cf2 \}\cf6  (to: \cf2 \{\cf4 tx[\cf6 'to'\cf4 ] \cf2 if \cf4 tx[\cf6 'to'\cf4 ] \cf2 else \cf6 'CREATION'\cf2 \}\cf6  | factory: \cf2 \{\cf4 to_lower == FACTORY_ADDRESS\cf2 \}\cf6 )"\cf4 )\
\
        \cf5 # Get XPL spent in the transaction\
        \cf4 dev_buy_xpl = \cf9 float\cf4 (Web3.from_wei(tx[\cf6 'value'\cf4 ], \cf6 'ether'\cf4 ))\
\
        \cf2 if \cf4 receipt[\cf6 'logs'\cf4 ]:\
            \cf9 print\cf4 (\cf6 f"  Logs count: \cf2 \{\cf9 len\cf4 (receipt[\cf6 'logs'\cf4 ])\cf2 \}\cf6 "\cf4 )\
            \cf2 for \cf4 i, log \cf2 in \cf9 enumerate\cf4 (receipt[\cf6 'logs'\cf4 ]):\
                topics_hex = [t.hex() \cf2 for \cf4 t \cf2 in \cf4 log[\cf6 'topics'\cf4 ]]\
                \cf2 if \cf4 i < \cf7 3\cf4 :  \cf5 # Print first 3\
                    \cf9 print\cf4 (\cf6 f"  Log \cf2 \{\cf4 i\cf2 \}\cf6 : addr=\cf2 \{\cf4 log[\cf6 'address'\cf4 ].lower()\cf2 \}\cf6  | topics=[\cf2 \{\cf6 ', '\cf4 .join(topics_hex)\cf2 \}\cf6 ]"\cf4 )\
\
        new_cas = []\
        \cf2 for \cf4 log \cf2 in \cf4 receipt[\cf6 'logs'\cf4 ]:\
            topics_hex = [t.hex() \cf2 for \cf4 t \cf2 in \cf4 log[\cf6 'topics'\cf4 ]]\
            \cf2 if \cf9 len\cf4 (topics_hex) >= \cf7 3 \cf2 and \cf4 topics_hex[\cf7 0\cf4 ] == TRANSFER_TOPIC \cf2 and \cf4 topics_hex[\cf7 1\cf4 ] == ZERO_ADDRESS_PADDED:\
                ca = log[\cf6 'address'\cf4 ].lower()\
                \cf2 if \cf4 ca \cf2 not in \cf4 seen_cas:\
                    new_cas.append(ca)\
                    \cf9 print\cf4 (\cf6 f"  -> Found new token mint: \cf2 \{\cf4 ca\cf2 \}\cf6 "\cf4 )\
            \cf2 if \cf9 len\cf4 (topics_hex) >= \cf7 2 \cf2 and \cf4 topics_hex[\cf7 0\cf4 ] == OWNERSHIP_TRANSFERRED_TOPIC:\
                ca = log[\cf6 'address'\cf4 ].lower()\
                \cf2 if \cf4 ca \cf2 not in \cf4 seen_cas:\
                    new_cas.append(ca)\
                    \cf9 print\cf4 (\cf6 f"  -> Found new token from OwnershipTransferred: \cf2 \{\cf4 ca\cf2 \}\cf6 "\cf4 )\
            \cf2 if \cf9 len\cf4 (topics_hex) >= \cf7 2 \cf2 and \cf4 topics_hex[\cf7 0\cf4 ] == DEPLOYED_TOPIC:\
                \cf2 if \cf9 len\cf4 (topics_hex) > \cf7 1 \cf2 and \cf4 topics_hex[\cf7 1\cf4 ].startswith(\cf6 '000000000000000000000000'\cf4 ):\
                    ca = \cf6 '0x' \cf4 + topics_hex[\cf7 1\cf4 ][-\cf7 40\cf4 :].lower()\
                    \cf2 if \cf4 Web3.is_address(ca) \cf2 and \cf4 ca \cf2 not in \cf4 seen_cas:\
                        new_cas.append(ca)\
                        \cf9 print\cf4 (\cf6 f"  -> Found new token from DYOR Deployed: \cf2 \{\cf4 ca\cf2 \}\cf6 "\cf4 )\
\
        \cf2 for \cf4 new_ca \cf2 in \cf9 list\cf4 (\cf9 set\cf4 (new_cas)):\
            \cf9 print\cf4 (\cf6 f"  Checking token: \cf2 \{\cf4 new_ca\cf2 \}\cf6 "\cf4 )\
            token_info = \cf2 await \cf4 get_token_info(w3, new_ca, tx[\cf6 'from'\cf4 ])\
            \cf2 if \cf4 token_info \cf2 is None\cf4 :\
                \cf9 print\cf4 (\cf6 f"  Not ERC20 or failed info - skipping \cf2 \{\cf4 new_ca\cf2 \}\cf6 "\cf4 )\
                \cf2 continue\
            \cf4 upper_symbol = token_info[\cf6 'symbol'\cf4 ].upper()\
            upper_name = token_info[\cf6 'name'\cf4 ].upper()\
            \cf2 if \cf6 'LP' \cf2 in \cf4 upper_symbol \cf2 or \cf6 'LP' \cf2 in \cf4 upper_name \cf2 or \cf4 upper_symbol \cf2 in \cf4 [\cf6 'WXPL'\cf4 , \cf6 'USPD'\cf4 , \cf6 'DYOR-LP'\cf4 ]:\
                \cf9 print\cf4 (\cf6 f"  Skipped LP/known: \cf2 \{\cf4 new_ca\cf2 \}\cf6 "\cf4 )\
                \cf2 continue\
            \cf4 creator = tx[\cf6 'from'\cf4 ]\
            creator_info = \cf2 await \cf4 get_creator_info(w3, creator, seen_cas)\
            \cf2 await \cf4 send_alert(bot, token_info, new_ca, creator, creator_info, dev_buy_xpl)\
            seen_cas.add(new_ca)\
            save_seen_cas(seen_cas)\
    \cf2 except \cf9 Exception \cf2 as \cf4 e:\
        \cf9 print\cf4 (\cf6 f"Tx process error for \cf2 \{\cf4 tx_hash\cf2 \}\cf6 : \cf2 \{\cf4 e\cf2 \}\cf6 "\cf4 )\
\
\cf2 async def \cf8 test_tx\cf4 (w3: Web3, seen_cas: Set[\cf9 str\cf4 ], bot):\
    tx_hash = \cf6 '87e2d3dae9c32e85507717355ad3e509f5f602162e88b5843dc3947e3544066f'\
    \cf2 await \cf4 process_tx(tx_hash, w3, seen_cas, bot)\
\
\cf2 async def \cf8 process_block\cf4 (block_number: \cf9 int\cf4 , w3: Web3, seen_cas: Set[\cf9 str\cf4 ], bot):\
    \cf2 try\cf4 :\
        block = w3.eth.get_block(block_number, \cf11 full_transactions\cf4 =\cf2 True\cf4 )\
        relevant_txs = [tx \cf2 for \cf4 tx \cf2 in \cf4 block[\cf6 'transactions'\cf4 ] \cf2 if\
                        \cf4 tx[\cf6 'to'\cf4 ] \cf2 is None or \cf4 (tx[\cf6 'to'\cf4 ] \cf2 and \cf4 tx[\cf6 'to'\cf4 ].lower() == FACTORY_ADDRESS)]\
        \cf5 # Limit concurrency to avoid overwhelming RPC\
        \cf4 tasks = [process_tx(tx[\cf6 'hash'\cf4 ].hex(), w3, seen_cas, bot) \cf2 for \cf4 tx \cf2 in \cf4 relevant_txs]\
        \cf2 if \cf4 tasks:\
            \cf2 await \cf4 asyncio.gather(*tasks, \cf11 return_exceptions\cf4 =\cf2 True\cf4 )\
    \cf2 except \cf9 Exception \cf2 as \cf4 e:\
        \cf9 print\cf4 (\cf6 f"Block process error for \cf2 \{\cf4 block_number\cf2 \}\cf6 : \cf2 \{\cf4 e\cf2 \}\cf6 "\cf4 )\
\
\cf2 async def \cf8 poll_blocks\cf4 (w3: Web3, seen_cas: Set[\cf9 str\cf4 ], bot):\
    last_block = w3.eth.block_number\
    retry_delay = \cf7 1\
    \cf4 retry_count = \cf7 0\
    \cf2 while True\cf4 :\
        \cf2 try\cf4 :\
            current_block = w3.eth.block_number\
            \cf2 if \cf4 current_block > last_block:\
                \cf2 for \cf4 block_num \cf2 in \cf9 range\cf4 (last_block + \cf7 1\cf4 , current_block + \cf7 1\cf4 ):\
                    \cf2 try\cf4 :\
                        \cf2 await \cf4 process_block(block_num, w3, seen_cas, bot)\
                    \cf2 except \cf9 Exception \cf2 as \cf4 e:\
                        \cf2 if \cf6 "429" \cf2 in \cf9 str\cf4 (e):\
                            retry_count += \cf7 1\
                            \cf4 delay = \cf9 min\cf4 (retry_delay * (\cf7 2 \cf4 ** retry_count), \cf7 30\cf4 )\
                            \cf9 print\cf4 (\cf6 f"Rate limit for block \cf2 \{\cf4 block_num\cf2 \}\cf6 . Wait \cf2 \{\cf4 delay\cf2 \}\cf6 s"\cf4 )\
                            \cf2 await \cf4 asyncio.sleep(delay)\
                            \cf2 continue\
                        \cf9 print\cf4 (\cf6 f"Block \cf2 \{\cf4 block_num\cf2 \}\cf6  error: \cf2 \{\cf4 e\cf2 \}\cf6 "\cf4 )\
                last_block = current_block\
                retry_count = \cf7 0\
            \cf2 await \cf4 asyncio.sleep(\cf7 0.1\cf4 )\
        \cf2 except \cf9 Exception \cf2 as \cf4 e:\
            \cf2 if \cf6 "429" \cf2 in \cf9 str\cf4 (e):\
                retry_count += \cf7 1\
                \cf4 delay = \cf9 min\cf4 (retry_delay * (\cf7 2 \cf4 ** retry_count), \cf7 30\cf4 )\
                \cf2 await \cf4 asyncio.sleep(delay)\
            \cf2 else\cf4 :\
                \cf9 print\cf4 (\cf6 f"Polling error: \cf2 \{\cf4 e\cf2 \}\cf6 "\cf4 )\
                \cf2 await \cf4 asyncio.sleep(\cf7 1\cf4 )\
\
\cf2 async def \cf8 connect_rpc\cf4 (endpoints):\
    \cf2 for \cf4 url \cf2 in \cf4 endpoints:\
        \cf2 try\cf4 :\
            w3 = Web3(Web3.HTTPProvider(url))\
            \cf2 if \cf4 w3.is_connected():\
                \cf9 print\cf4 (\cf6 f"Connected to \cf2 \{\cf4 url\cf2 \}\cf6 "\cf4 )\
                \cf2 return \cf4 w3\
        \cf2 except \cf9 Exception \cf2 as \cf4 e:\
            \cf9 print\cf4 (\cf6 f"Connection error for \cf2 \{\cf4 url\cf2 \}\cf6 : \cf2 \{\cf4 e\cf2 \}\cf6 "\cf4 )\
    \cf2 return None\
\
async def \cf8 main\cf4 ():\
    bot = telebot.TeleBot(BOT_TOKEN)\
    seen_cas = load_seen_cas()\
    \cf9 print\cf4 (\cf6 f"Loaded \cf2 \{\cf9 len\cf4 (seen_cas)\cf2 \}\cf6  seen CAs. Clear for test."\cf4 )\
    w3 = \cf2 await \cf4 connect_rpc(RPC_ENDPOINTS)\
    \cf2 if not \cf4 w3:\
        \cf9 print\cf4 (\cf6 "All RPCs failed! Exiting..."\cf4 )\
        \cf2 return\
    await \cf4 poll_blocks(w3, seen_cas, bot)\
\
\cf2 if \cf4 __name__ == \cf6 "__main__"\cf4 :\
    asyncio.run(main())\
}