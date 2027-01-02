#!/usr/bin/env python3
"""Check scripts/macos-local-user.sh against a directory that refuses a password without the SecureToken mark, and a per-user keybag."""
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[2] / 'scripts/macos-local-user.sh'
MARK = ';DisabledTags;SecureToken'

# opendirectoryd of 26C5035r on a keystore without unlock records: a password change of an eligible record
# ends in "Failed to create first SEP credential" and stores nothing; a marked record keeps a ShadowHash.
TOOLS = r'''#!{python}
import json, os, sys
state = os.environ['FAKE_STATE']
db = json.load(open(state))
tool, args = os.path.basename(sys.argv[0]), sys.argv[1:]
db['calls'].append([tool] + args)
users, status = db['users'], 0
def typed():
    return sys.stdin.buffer.raw.readline().decode().rstrip('\n')
if tool == 'id':
    if args == ['-u']:
        print(db['euid'])
    elif args == ['-A']:
        print('auid=%d\nmask.success=0xffffffff\nasid=100001' % db.get('session_uid', 501))
elif tool == 'dscl':
    verb = args[1]
    name = args[2].rpartition('/')[2] if len(args) > 2 else ''
    if verb == '-list':
        for user, record in users.items():
            print(user, record.get('UniqueID', [''])[0])
    elif verb == '-create':
        record = users.setdefault(name, {{}})
        if len(args) > 3:
            record[args[3]] = args[4:]
    elif verb == '-append':
        users[name].setdefault(args[3], []).extend(args[4:])
    elif verb == '-delete':
        del users[name]
    elif name not in users:
        status = 56
    elif verb == '-read':
        if args[3] in users[name]:
            print(args[3] + ': ' + ' '.join(users[name][args[3]]))
        else:
            print('No such key: ' + args[3])
    elif verb == '-passwd':
        password = typed()
        authority = users[name].get('AuthenticationAuthority', [])
        if '{mark}' not in authority or db.get('refuse_passwd'):
            status = 78
        else:
            users[name]['hash'] = password
            if ';ShadowHash;HASHLIST:<X>' not in authority:
                authority.append(';ShadowHash;HASHLIST:<X>')
    elif verb == '-authonly':
        password = typed()
        status = 0 if users[name].get('hash') == password else 10
elif tool == 'dseditgroup':
    db['admins'].append(args[args.index('-a') + 1])
elif tool == 'defaults':
    status = 0 if db.get('auto_login') else 1
    print(db.get('auto_login') or '')
elif tool == 'sudo':
    # securityd checks the new password against the keybag as the owner of the audit session, which sudo does not change.
    lines, bag, me = [sys.stdin.readline().rstrip('\n') for _ in range(3)], db['keybag'], str(db.get('session_uid', 501))
    known = not bag or not bag['users'] or lines[1] in (bag['users'].get(me, bag['users'].get('shared')), bag['pending'].get(me))
    if known and db.get('login_keychain') == lines[0] and lines[1] == lines[2]:
        db['login_keychain'] = lines[1]
    else:
        status = 1
elif tool == 'sysctl':
    if args == ['-n', 'kern.bootargs']:
        print('aks=1 ' + ('aks-keybag=1' if db.get('old_kernel') else ''))
    elif db['keybag'] is None:
        status = 1
    else:
        bag = db['keybag']
        print('v1=%d users=' % bag['v1'] + ','.join(u + ('+' if u in bag['pending'] else '') for u in bag['users']))
elif tool == 'keystore':
    import struct
    magic, op, auth, uid, n, m, current, new = struct.unpack('<6I256s256s', sys.stdin.buffer.read())
    assert magic == 0x55534158 and not current[n:].strip(b'\0') and not new[m:].strip(b'\0')
    current, new, bag = current[:n].decode(), new[:m].decode(), db['keybag']
    db['requests'].append([op, auth, uid])
    # The rules of KeybagEngine in AppleKeyStoreState (NativeKeyStoreKeybag.h). A bag is converted once any account has an own entry.
    # The first one leaves the former bag in place (v1), until an own entry opens a bag that was read in the new format (reread).
    entry, me, target = bag['users'], str(auth), 'shared' if uid == 0xffffffff else str(uid)
    converted = any(user != 'shared' for user in entry)
    own = me if me in entry else 'shared'
    pending = bag['pending'].get(me)
    if db.get('fail_op') == op:
        status = 5
    elif own not in entry:
        status = 2
    elif op == 1 and auth == uid and (bag['v1'] or not converted):
        status = 16
    elif op == 1 and auth != uid and target in entry:
        status = 5
    elif op == 3 and target in (me, own):
        status = 22
    elif op == 3 and target not in entry:
        status = 2
    elif op == 3 and target == 'shared' and bag['v1']:
        status = 16
    elif current not in (entry[own], pending):
        status = 80
    else:
        if current == pending:
            entry[me] = bag['pending'].pop(me)
        if op == 1 and auth == uid:
            entry[me] = entry[own]
            bag['pending'][me] = new
        elif op == 1:
            entry[target] = new
        elif op == 3:
            del entry[target]
        elif own == 'shared':
            entry[me] = entry['shared']
        elif bag['v1'] and bag['reread']:
            bag['v1'] = 0
        if not converted and any(user != 'shared' for user in entry):
            bag['v1'], bag['reread'] = 1, 0
json.dump(db, open(state, 'w'))
sys.exit(status)
'''

# The script's own Perl runs; only its system call goes to the keystore above. xnu's errno values, as numbers.
PERL_MODULE = r'''package FakeKeystore;
BEGIN {{ *CORE::GLOBAL::syscall = sub {{
    my ($number, $name, $length, $old, $oldlen, $new, $newlen) = @_;
    die 'wrong call' unless $number == 274 && $name eq "kern.unixnu_aks_users\0" && $length == 21 && $newlen == length $new;
    open my $k, '|-', 'keystore' or die; binmode $k; print $k $new; close $k;
    $! = $? >> 8; return $? ? -1 : 0;
}} }}
1;
'''


class LocalUserTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        root = Path(self.directory.name)
        self.state = root / 'state.json'
        self.bin = root / 'bin'
        self.bin.mkdir()
        for tool in ('id', 'dscl', 'dseditgroup', 'createhomedir', 'defaults', 'sudo', 'sysctl', 'keystore'):
            path = self.bin / tool
            path.write_text(TOOLS.format(python=sys.executable, mark=MARK))
            path.chmod(0o755)
        (root / 'FakeKeystore.pm').write_text(PERL_MODULE.format())
        self.kcpassword = root / 'kcpassword'
        script = SCRIPT.read_text()
        self.assertEqual(script.count('/private/etc/kcpassword'), 1)
        self.script = root / 'script.sh'
        self.script.write_text(script.replace('/private/etc/kcpassword', str(self.kcpassword)))
        self.save({'root': {'UniqueID': ['0']},
                   'unixnu': {'UniqueID': ['501'], 'AuthenticationAuthority': [';ShadowHash;HASHLIST:<X>'],
                              'hash': 'old'}})

    def save(self, users, euid=0, keybag=None, **more):
        self.state.write_text(json.dumps({'users': users, 'admins': [], 'calls': [], 'requests': [], 'euid': euid,
                                          'keybag': keybag, **more}))

    def log_in(self, uid, password):
        """What the keybag does when an account logs in; the same as a check of its passcode."""
        request = struct.pack('<6I256s256s', 0x55534158, 2, int(uid), 0, len(password), 0, password.encode(), b'')
        subprocess.run([str(self.bin / 'keystore')], input=request, check=True, env=dict(os.environ, FAKE_STATE=str(self.state)))

    def save_two(self, entries, v1=0, **more):
        """unixnu and second with the passwords of their entries, or 'common'."""
        self.keychain = Path(self.directory.name) / 'Home/Library/Keychains/login.keychain-db'
        self.keychain.parent.mkdir(parents=True, exist_ok=True)
        self.keychain.touch()
        users = {name: {'UniqueID': [uid], 'hash': entries.get(uid, 'common'),
                        'NFSHomeDirectory': [str(self.keychain.parents[2])],
                        'AuthenticationAuthority': [MARK, ';ShadowHash;HASHLIST:<X>']}
                 for name, uid in (('unixnu', '501'), ('second', '502'))}
        self.save(users, keybag={'users': dict(entries), 'pending': {}, 'v1': v1, 'reread': 1}, **more)

    def restart(self):
        db = self.load()
        db['keybag']['reread'] = 1
        self.state.write_text(json.dumps(db))

    def load(self):
        return json.loads(self.state.read_text())

    def run_script(self, *args, typed=(), sudo_user=''):
        environment = dict(os.environ, PATH=f'{self.bin}:{os.environ["PATH"]}', FAKE_STATE=str(self.state),
                           PERL5LIB=self.directory.name, PERL5OPT='-MFakeKeystore', SUDO_USER=sudo_user)
        return subprocess.run(['sh', str(self.script), *args], input=''.join(line + '\n' for line in typed),
                              text=True, capture_output=True, env=environment)

    def test_create_keeps_a_password_hash_and_no_token(self):
        result = self.run_script('create', 'guest1', '--real-name', 'Guest One', typed=('right pass', 'right pass'))
        self.assertEqual(result.returncode, 0, result.stderr)
        db = self.load()
        record = db['users']['guest1']
        self.assertEqual(record['hash'], 'right pass')
        self.assertIn(MARK, record['AuthenticationAuthority'])
        self.assertEqual(record['UniqueID'], ['502'])
        self.assertEqual(record['RealName'], ['Guest One'])
        self.assertEqual(record['NFSHomeDirectory'], ['/Users/guest1'])
        self.assertEqual(db['admins'], [])
        self.assertIn(['createhomedir', '-c', '-u', 'guest1'], db['calls'])

    def test_record_is_locked_and_marked_before_the_password(self):
        self.run_script('create', 'guest1', typed=('p', 'p'))
        verbs = [call[2:] for call in self.load()['calls'] if call[0] == 'dscl' and '/Users/guest1' in call]
        password = next(i for i, call in enumerate(verbs) if call[0] == '-passwd')
        self.assertLess(verbs.index(['-create', '/Users/guest1', 'Password', '*']), password)
        self.assertLess(verbs.index(['-create', '/Users/guest1', 'AuthenticationAuthority', MARK]), password)

    def test_admin_membership_follows_the_confirmed_password(self):
        result = self.run_script('create', 'guest1', '--admin', typed=('p', 'p'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.load()['admins'], ['guest1'])

    def test_failed_create_leaves_no_account(self):
        for typed in (('', ''), ('one', 'two')):
            with self.subTest(typed=typed):
                self.save({'unixnu': {'UniqueID': ['501']}})
                result = self.run_script('create', 'guest1', '--admin', typed=typed)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn('guest1', self.load()['users'])
                self.assertEqual(self.load()['admins'], [])

    def test_password_repairs_an_existing_account(self):
        self.save({'broken': {'UniqueID': ['502'], 'Password': ['*']}})
        result = self.run_script('password', 'broken', typed=('new', 'new'))
        self.assertEqual(result.returncode, 0, result.stderr)
        record = self.load()['users']['broken']
        self.assertEqual(record['hash'], 'new')
        self.assertEqual(record['AuthenticationAuthority'].count(MARK), 1)
        self.assertEqual(self.run_script('password', 'broken', typed=('new', 'next', 'next')).returncode, 0)
        self.assertEqual(self.load()['users']['broken']['AuthenticationAuthority'].count(MARK), 1)

    def test_empty_password_is_never_set(self):
        result = self.run_script('password', 'unixnu', typed=('old', '', ''))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.load()['users']['unixnu']['hash'], 'old')

    def test_password_needs_the_current_one(self):
        self.assertNotEqual(self.run_script('password', 'unixnu', typed=('wrong', 'new', 'new')).returncode, 0)
        self.assertEqual(self.load()['users']['unixnu']['hash'], 'old')
        result = self.run_script('password', 'unixnu', typed=('old', 'new', 'new'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.load()['users']['unixnu']['hash'], 'new')

    def test_password_is_never_an_argument(self):
        result = self.run_script('create', 'guest1', typed=('s3cret-typed', 's3cret-typed'))
        self.assertNotIn('s3cret-typed', json.dumps(self.load()['calls']) + result.stdout + result.stderr)

    def test_password_moves_the_users_keybag_entry(self):
        self.save_two({'501': 'one', '502': 'two', 'shared': 'common'}, login_keychain='two', session_uid=502)
        result = self.run_script('password', 'second', typed=('two', "n'e\\w $x", "n'e\\w $x"))
        self.assertEqual(result.returncode, 0, result.stderr)
        db = self.load()
        self.assertEqual(db['users']['second']['hash'], "n'e\\w $x")
        self.assertEqual(db['keybag'], {'users': {'501': 'one', '502': "n'e\\w $x", 'shared': 'common'}, 'pending': {}, 'v1': 0, 'reread': 1})
        self.assertEqual(db['requests'], [[1, 502, 502], [2, 502, 0]])
        self.assertEqual(db['login_keychain'], "n'e\\w $x")
        self.assertFalse(self.kcpassword.exists())
        self.assertIn('drop-shared', result.stdout)

    def test_the_login_keychain_waits_for_a_session_of_its_user(self):
        self.save_two({'501': 'one', '502': 'two', 'shared': 'common'}, login_keychain='two', session_uid=501)
        result = self.run_script('password', 'second', typed=('two', 'new', 'new'))
        self.assertEqual(result.returncode, 0, result.stderr)
        db = self.load()
        self.assertEqual((db['users']['second']['hash'], db['keybag']['users']['502'], db['login_keychain']), ('new', 'new', 'two'))
        self.assertFalse([call for call in db['calls'] if call[0] == 'sudo'])
        self.assertIn('log in as second', result.stdout)
        self.assertIn('security set-keychain-password ~/Library/Keychains/login.keychain-db', result.stdout)

    def test_the_login_keychain_is_told_about_only_where_it_changes(self):
        for name, old, session, keychain in (('unixnu', 'one', 501, True), ('second', 'two', 501, False)):
            with self.subTest(name=name):
                self.save_two({'501': 'one', '502': 'two'}, login_keychain=old, session_uid=session)
                if not keychain:
                    self.keychain.unlink()
                result = self.run_script('password', name, typed=(old, 'new', 'new'))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.load()['login_keychain'], 'new' if keychain else old)
                self.assertNotIn('set-keychain-password', result.stdout + result.stderr)

    def test_a_keychain_with_another_password_is_reported(self):
        self.save_two({'501': 'one', '502': 'two'}, login_keychain='older', session_uid=502)
        result = self.run_script('password', 'second', typed=('two', 'new', 'new'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('set-keychain-password', result.stdout)

    def test_the_directory_refusing_keeps_the_old_password(self):
        self.save_two({'501': 'one', '502': 'two'}, refuse_passwd=True, login_keychain='two')
        self.assertNotEqual(self.run_script('password', 'second', typed=('two', 'new', 'new')).returncode, 0)
        db = self.load()
        self.assertEqual((db['users']['second']['hash'], db['keybag']['users']['502'], db['login_keychain']), ('two', 'two', 'two'))

    def test_the_keybag_refusing_changes_nothing(self):
        for entry, v1, more, word in (('two', 1, {}, 'restart'), ('other', 0, {}, '--with'), ('two', 0, {'fail_op': 1}, 'keybag')):
            with self.subTest(word=word):
                self.save_two({'501': 'one', '502': entry}, v1=v1, **more)
                db = self.load()
                db['users']['second']['hash'] = 'two'
                self.state.write_text(json.dumps(db))
                result = self.run_script('password', 'second', typed=('two', 'new', 'new'))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(word, result.stderr)
                self.assertEqual(self.load()['users'], db['users'])
                self.assertEqual(self.load()['keybag'], db['keybag'])

    def test_a_former_password_that_was_not_retired_is_reported(self):
        self.save_two({'501': 'one', '502': 'two'}, fail_op=2)
        result = self.run_script('password', 'second', typed=('two', 'new', 'new'))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('log in', result.stderr)
        self.assertEqual(self.load()['keybag']['pending'], {'502': 'new'})

    def test_another_users_password_replaces_a_forgotten_one(self):
        self.save_two({'501': 'one', '502': 'forgotten'})
        result = self.run_script('password', 'second', '--with', 'unixnu', typed=('one', 'new', 'new'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.load()['users']['second']['hash'], 'new')
        self.assertEqual(self.load()['keybag']['users'], {'501': 'one', '502': 'new'})
        self.save_two({'501': 'one', '502': 'forgotten'})
        before = self.load()
        for args, typed in ((('second', '--with', 'unixnu'), ('bad', 'new', 'new')), (('second', '--with', 'second'), ('x', 'new', 'new')),
                            (('second', '--with', 'nobody1'), ('x', 'new', 'new'))):
            self.assertNotEqual(self.run_script('password', *args, typed=typed).returncode, 0)
            self.assertEqual((self.load()['users'], self.load()['keybag']), (before['users'], before['keybag']))

    def test_replacing_waits_while_the_former_keybag_is_kept(self):
        self.save_two({'501': 'one', '502': 'two'}, v1=1)
        result = self.run_script('password', 'second', '--with', 'unixnu', typed=('one', 'new', 'new'))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('restart', result.stderr)
        self.assertEqual(self.load()['users']['second']['hash'], 'two')

    def test_a_change_before_the_conversion_only_starts_it(self):
        self.save_two({'shared': 'common'})
        users = self.load()['users']
        self.assertIn('not started', self.run_script('status').stdout)
        result = self.run_script('password', 'second', typed=('common', 'new', 'new'))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('restart', result.stderr)
        self.assertEqual(self.load()['users'], users)
        self.assertEqual(self.load()['keybag'], {'users': {'shared': 'common', '502': 'common'}, 'pending': {}, 'v1': 1, 'reread': 0})
        # Before the restart nothing confirms the conversion, however often the password is used.
        self.assertIn('restart', self.run_script('password', 'second', typed=('common', 'new', 'new')).stderr)
        self.assertIn('waiting', self.run_script('status').stdout)
        self.restart()
        self.log_in('502', 'common')
        self.assertIn('complete', self.run_script('status').stdout)
        result = self.run_script('password', 'second', typed=('common', 'new', 'new'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.load()['keybag']['users'], {'shared': 'common', '502': 'new'})

    def test_a_password_changed_elsewhere_before_the_conversion_is_told_apart(self):
        self.save_two({'shared': 'common'})
        db = self.load()
        db['users']['second']['hash'] = 'elsewhere'
        self.state.write_text(json.dumps(db))
        result = self.run_script('password', 'second', typed=('elsewhere', 'new', 'new'))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('--with', result.stderr)
        self.assertNotIn('restart', result.stderr)
        self.assertEqual((self.load()['users'], self.load()['keybag']), (db['users'], db['keybag']))
        # The common passcode, given for another account, lets the account in with a new password.
        result = self.run_script('password', 'second', '--with', 'unixnu', typed=('common', 'new', 'new'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.load()['users']['second']['hash'], 'new')
        self.assertEqual(self.load()['keybag']['users'], {'shared': 'common', '501': 'common', '502': 'new'})

    def test_status_names_nobody(self):
        for entries, v1, state, own, common in (({'shared': 'common'}, 0, 'not started', '0 of 2', 'still accepted'),
                                                ({'shared': 'common', '501': 'one'}, 1, 'waiting', '1 of 2', 'still accepted'),
                                                ({'shared': 'common', '501': 'one'}, 0, 'complete', '1 of 2', 'still accepted'),
                                                ({'501': 'one', '502': 'two'}, 0, 'complete', '2 of 2', 'removed')):
            with self.subTest(state=state, own=own):
                self.save_two(entries, v1=v1)
                result = self.run_script('status')
                self.assertEqual(result.returncode, 0, result.stderr)
                for word in (state, own, common):
                    self.assertIn(word, result.stdout)
                for word in ('unixnu', 'second', '501', '502'):
                    self.assertNotIn(word, result.stdout)
                self.assertEqual(self.load()['requests'], [])
        self.save_two({})
        self.assertIn('no separate', self.run_script('status').stdout)

    def test_create_adds_a_keybag_entry(self):
        # 503 was used by a deleted account, whose entry is still there.
        for entries in ({'501': 'one', '502': 'two', 'shared': 'common'}, {'501': 'one', '502': 'two', '503': 'stale'}):
            self.save_two(entries, v1=1)
            result = self.run_script('create', 'guest1', typed=('one', 'new', 'new'), sudo_user='unixnu')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.load()['keybag']['users'], {**entries, '503': 'new'})
        self.save_two({'501': 'one', '502': 'two'})
        self.assertEqual(self.run_script('create', 'guest1', '--with', 'second', typed=('two', 'new', 'new')).returncode, 0)

    def test_create_without_a_known_password_creates_nothing(self):
        for typed, sudo_user in ((('bad', 'new', 'new'), 'unixnu'), (('one', 'new', 'new'), '')):
            self.save_two({'501': 'one', '502': 'two'})
            result = self.run_script('create', 'guest1', typed=typed, sudo_user=sudo_user)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn('guest1', self.load()['users'])
            self.assertEqual(self.load()['keybag']['users'], {'501': 'one', '502': 'two'})

    def test_a_keybag_failure_removes_the_new_account(self):
        self.save_two({'501': 'one', '502': 'two'}, fail_op=1)
        self.assertNotEqual(self.run_script('create', 'guest1', typed=('one', 'new', 'new'), sudo_user='unixnu').returncode, 0)
        self.assertNotIn('guest1', self.load()['users'])

    def test_a_keybag_without_any_passcode_is_left_alone(self):
        self.save_two({})
        self.assertEqual(self.run_script('password', 'second', typed=('common', 'new', 'new')).returncode, 0)
        self.assertEqual(self.run_script('create', 'guest1', typed=('new', 'new')).returncode, 0)
        self.assertEqual(self.load()['requests'], [])

    def test_an_older_kernel_gets_a_warning(self):
        self.save_two({}, old_kernel=True)
        db = self.load()
        db['keybag'] = None
        self.state.write_text(json.dumps(db))
        result = self.run_script('password', 'second', typed=('common', 'new', 'new'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('one passcode for all accounts', result.stderr)

    def test_auto_login_follows_the_new_password(self):
        for name, uid in (('unixnu', '501'), ('second', '502')):
            self.save_two({'501': 'one', '502': 'two'}, auto_login='second')
            self.kcpassword.write_bytes(b'former')
            old = self.load()['users'][name]['hash']
            result = self.run_script('password', name, typed=(old, 'twelve bytes', 'twelve bytes'))
            self.assertEqual(result.returncode, 0, result.stderr)
            if name == 'unixnu':
                self.assertEqual(self.kcpassword.read_bytes(), b'former')
                continue
            key = bytes.fromhex('7d895223d2bcddeaa3b91f')
            data = self.kcpassword.read_bytes()
            plain = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
            self.assertEqual(plain, b'twelve bytes'.ljust(24, b'\0'))
            self.assertEqual(self.kcpassword.stat().st_mode & 0o777, 0o600)

    def test_drop_shared_needs_every_account_to_have_an_entry(self):
        for entries, v1, typed, done in (({'501': 'one', '502': 'two', 'shared': 'common'}, 0, 'two', True),
                                         ({'501': 'one', '502': 'two', 'shared': 'common'}, 0, 'common', False),
                                         ({'501': 'one', '502': 'two', 'shared': 'common'}, 1, 'two', False),
                                         ({'502': 'two', 'shared': 'common'}, 0, 'two', False)):
            with self.subTest(entries=entries, v1=v1, typed=typed):
                self.save_two(entries, v1=v1)
                result = self.run_script('drop-shared', 'second', typed=(typed,))
                self.assertEqual(result.returncode == 0, done, result.stderr)
                self.assertEqual('shared' in self.load()['keybag']['users'], not done)

    def test_keybag_passwords_are_never_arguments(self):
        self.save_two({'501': 'one-s3cret', '502': 'two-s3cret'}, auto_login='second', login_keychain='two-s3cret', session_uid=502)
        for args, typed in ((('password', 'second'), ('two-s3cret', 'new-s3cret', 'new-s3cret')),
                            (('create', 'guest1', '--with', 'unixnu'), ('one-s3cret', 'g-s3cret', 'g-s3cret'))):
            result = self.run_script(*args, typed=typed)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn('s3cret', json.dumps(self.load()['calls']) + result.stdout + result.stderr)

    def test_a_password_getpass_would_cut_is_refused(self):
        self.save_two({'501': 'one', '502': 'two'})
        for length, accepted in ((127, True), (128, False)):
            result = self.run_script('password', 'second', typed=('two', 'x' * length, 'x' * length))
            self.assertEqual(result.returncode == 0, accepted, result.stderr)
            self.save_two({'501': 'one', '502': 'two'})

    def test_refusals_change_nothing(self):
        token = {'UniqueID': ['502'], 'AuthenticationAuthority': [';ShadowHash;HASHLIST:<X>', ';SecureToken;']}
        for users, euid, args in (
                ({}, 501, ('create', 'guest1')),
                ({'unixnu': {'UniqueID': ['501']}}, 0, ('create', 'unixnu')),
                ({}, 0, ('create', '../x')),
                ({}, 0, ('create', 'guest1', '--real-name')),
                ({}, 0, ('create', 'guest1', '--unknown')),
                ({}, 0, ('password', 'missing')),
                ({'_www': {'UniqueID': ['70']}}, 0, ('password', '_www')),
                ({'token': token}, 0, ('password', 'token')),
                ({}, 0, ('password', 'unixnu', '--with')),
                ({'unixnu': {'UniqueID': ['501']}}, 0, ('drop-shared', 'unixnu')),
                ({}, 0, ())):
            with self.subTest(args=args, euid=euid):
                self.save(users, euid)
                self.assertNotEqual(self.run_script(*args, typed=('p', 'p')).returncode, 0)
                self.assertEqual(self.load()['users'], users)


if __name__ == '__main__':
    unittest.main()
