#!/bin/sh
# Local accounts on a running UniXNU macOS. Run on the device as root:
#
#   sudo sh macos-local-user.sh create NAME [--real-name TEXT] [--admin] [--with USER]
#   sudo sh macos-local-user.sh password NAME [--with USER]
#   sudo sh macos-local-user.sh drop-shared NAME
#   sudo sh macos-local-user.sh status
#
# opendirectoryd adds a SecureToken to the first account that sets a password and drops the whole change when that
# fails. A SecureToken needs an APFS unlock record, whose key APFS keeps in effaceable storage; without it the record
# fails with ENXIO. The ;DisabledTags;SecureToken authority marks an account that gets no SecureToken: opendirectoryd
# then stores and checks its password as a ShadowHash.
#
# The keybag, which protects the keychains, holds a passcode of its own for each account. Only a passcode it knows can
# add another, so a new account or a forgotten password needs the password of a second account: --with USER, by
# default the one that called sudo.
set -u

MARK=';DisabledTags;SecureToken'
KCPASSWORD=/private/etc/kcpassword
SHARED=4294967295

die() { echo "macos-local-user: $*" >&2; exit 1; }
usage() { die 'usage: create NAME [--real-name TEXT] [--admin] [--with USER] | password NAME [--with USER] | drop-shared NAME | status'; }
authority() { dscl . -read "/Users/$1" AuthenticationAuthority 2>/dev/null; }
uid_of() { echo "$uids" | awk -v name="$1" '$1 == name { print $2 }'; }

# Passwords go through standard input only: as arguments they would show in ps.
ask() {
    printf '%s: ' "$1" >&2
    if [ -t 0 ]; then
        trap 'stty echo; exit 1' INT TERM HUP
        stty -echo
    fi
    IFS= read -r answer || answer=
    if [ -t 0 ]; then
        stty echo
        trap - INT TERM HUP
    fi
    echo >&2
}
ask_new() {
    ask "New password for $1"
    new=$answer
    ask 'The same password again'
    [ "$new" = "$answer" ] || die 'the two passwords differ; nothing was changed'
    [ -n "$new" ] || die 'an empty password is not accepted; nothing was changed'
    # dscl reads at most 127 bytes and would silently store the start of a longer one.
    [ "$(printf %s "$new" | wc -c)" -le 127 ] || die 'the password is longer than 127 bytes; nothing was changed'
}

# Without a controlling terminal dscl and security read a password from standard input.
no_terminal() { perl -MPOSIX -e 'my $p = fork; if ($p) { waitpid $p, 0; exit($? >> 8 || ($? ? 1 : 0)) } POSIX::setsid(); exec @ARGV or exit 127' "$@"; }
password_is() { printf '%s\n' "$2" | no_terminal dscl . -authonly "$1" >/dev/null 2>&1; }
set_password() {
    printf '%s\n' "$2" | no_terminal dscl . -passwd "/Users/$1" >/dev/null || { echo 'opendirectoryd refused the password' >&2; return 1; }
    password_is "$1" "$2" || { echo 'opendirectoryd did not store the password' >&2; return 1; }
    case $(authority "$1") in *';ShadowHash;'*) ;; *) echo 'no ShadowHash was stored' >&2; return 1 ;; esac
}

# keybag OP AUTH_UID PASSWORD UID [NEW]: struct sheng_aks_users_request of the kernel. OP 1 sets the passcode of UID, 2 checks the one of
# AUTH_UID and retires its former one, 3 removes the one of UID. The status is the errno.
keybag() {
    printf '%s\n%s\n' "$3" "${5-}" | perl -e '
        binmode STDIN; my ($auth, $new) = map { my $l = <STDIN>; chomp $l; $l } 1, 2;
        my $request = pack("L6 a256 a256", 0x55534158, $ARGV[0], $ARGV[1], $ARGV[2], length $auth, length $new, $auth, $new);
        my $name = "kern.unixnu_aks_users\0";
        syscall(274, $name, length($name) - 1, 0, 0, $request, length $request) == 0 or exit($! + 0 || 255)' "$1" "$2" "$4"
}
keybag_users() { sysctl -n kern.unixnu_aks_users 2>/dev/null; }
keybag_has() { case ",${bag#*users=}," in *",$1,"* | *",$1+,"*) return 0 ;; esac; return 1; }
# A keybag starts with one common passcode. The first use of a passcode by an account gives that account its own and starts the conversion;
# the former format is kept until an own passcode has been used after a restart, and no passcode can change before that.
conversion() {
    case $bag in
    '') echo none ;;
    'v1=0 users=shared') echo not-started ;;
    v1=1*) echo waiting ;;
    *) echo complete ;;
    esac
}
keybag_error() {
    case $1 in
    80) echo 'the keybag does not accept that password' ;;
    35) echo 'too many wrong passwords; wait a few minutes' ;;
    16) echo 'the keybag still keeps its former format: restart, log in, and run this command again' ;;
    *) echo "the keybag returned error $1" ;;
    esac
}

former_password() {
    echo "the keybag does not know the current password of $name, so the password was changed in another way; nothing was changed here. Set the password that the keybag knows again the same way and log in with it, or use --with USER"
}

# Reads the password of $with into $helper and checks it against the keybag.
ask_helper() {
    [ -n "$with" ] || die 'the keybag needs the password of an account it knows; add --with USER'
    with_uid=$(uid_of "$with")
    [ -n "$with_uid" ] || die "no local user $with"
    [ "$with" != "$name" ] || die '--with needs another account'
    ask "Password of $with"
    helper=$answer
    [ -n "$helper" ] || die 'no password given; nothing was changed'
    keybag 2 "$with_uid" "$helper" 0 || die "$(keybag_error $?); nothing was changed"
}
enter_with_helper() {
    if keybag_has "$2"; then
        keybag 3 "$with_uid" "$helper" "$2" || { keybag_error $? >&2; return 1; }
    fi
    keybag 1 "$with_uid" "$helper" "$2" "$1" || { keybag_error $? >&2; return 1; }
}

update_auto_login() {
    [ "$(defaults read /Library/Preferences/com.apple.loginwindow autoLoginUser 2>/dev/null)" = "$1" ] && [ -e "$KCPASSWORD" ] || return 0
    printf %s "$2" | perl -e '
        binmode STDIN; local $/; my $data = <STDIN> . "\0"; $data .= "\0" x (-length($data) % 12);
        my $key = pack("H*", "7d895223d2bcddeaa3b91f"); $key x= length($data) / length($key) + 1;
        umask 077; unlink "$ARGV[0].new"; open my $f, ">", "$ARGV[0].new" or exit 1; binmode $f;
        print $f $data ^ substr($key, 0, length $data) or exit 1; close $f or exit 1; rename "$ARGV[0].new", $ARGV[0] or exit 1' "$KCPASSWORD" ||
        echo 'warning: automatic login keeps the former password and will stop at the login window' >&2
}
# securityd checks the new password against the keybag as the owner of the audit session, and sudo stays in the caller's. From another
# user's session that check fails and counts as a wrong password of that user.
update_login_keychain() {
    [ -e "$home/Library/Keychains/login.keychain-db" ] || return 0
    [ "$(id -A 2>/dev/null | sed -n 's/^auid=//p')" = "$uid" ] &&
        printf '%s\n%s\n%s\n' "$2" "$3" "$3" |
        no_terminal sudo -H -u "$1" security set-keychain-password "$home/Library/Keychains/login.keychain-db" >/dev/null 2>&1 && return 0
    keychain_left=1
}

[ "$(id -u)" = 0 ] || die 'run as root (sudo)'
[ "$*" != status ] || set -- status root
[ $# -ge 2 ] || usage
action=$1 name=$2 with=${SUDO_USER-} with_given=
shift 2
case $name in *[!a-z0-9_-]* | [!a-z]*) die 'NAME needs lowercase letters, digits, _ or -, and starts with a letter' ;; esac
[ ${#name} -le 31 ] || die 'NAME is longer than 31 characters'
real_name=$name admin=
while [ $# -gt 0 ]; do
    case $action$1 in
    create--real-name) [ $# -ge 2 ] || usage; real_name=$2; shift 2 ;;
    create--admin) admin=1; shift ;;
    create--with | password--with) [ $# -ge 2 ] || usage; with=$2 with_given=1; shift 2 ;;
    *) usage ;;
    esac
done
uids=$(dscl . -list /Users UniqueID) || die 'cannot list the local users'
uid=$(uid_of "$name")

# Empty when the kernel has no keybag passcodes to keep in step with the accounts.
bag=$(keybag_users) || bag=
case $bag in
*users=?*) ;;
'') case $(sysctl -n kern.bootargs 2>/dev/null) in
    *aks-keybag=1*) echo 'warning: this kernel has one passcode for all accounts; with another password the keychains stay locked' >&2 ;;
    esac ;;
*) bag= ;;
esac

case $action in
create)
    [ -z "$uid" ] || die "$name exists; use: password $name"
    uid=$(echo "$uids" | awk 'BEGIN { max = 500 } $2 > max { max = $2 } END { print max + 1 }')
    path=/Users/$name
    [ -z "$bag" ] || ask_helper
    ask_new "$name"
    if ! { dscl . -create "$path" &&
        dscl . -create "$path" Password '*' &&
        dscl . -create "$path" AuthenticationAuthority "$MARK" &&
        dscl . -create "$path" UniqueID "$uid" &&
        dscl . -create "$path" PrimaryGroupID 20 &&
        dscl . -create "$path" RealName "$real_name" &&
        dscl . -create "$path" UserShell /bin/zsh &&
        dscl . -create "$path" NFSHomeDirectory "$path" &&
        set_password "$name" "$new" &&
        { [ -z "$bag" ] || enter_with_helper "$new" "$uid"; }; }; then
        dscl . -delete "$path"
        die "$name was not created"
    fi
    createhomedir -c -u "$name" || die "$name exists, but its home was not created"
    if [ -n "$admin" ]; then
        dseditgroup -o edit -a "$name" -t user admin || die "$name exists, but is not an administrator"
    fi
    echo "Created $name, uid $uid"
    ;;
password)
    [ -n "$uid" ] || die "no local user $name"
    [ "$uid" -ge 501 ] || die "$name is a system account"
    current=$(authority "$name")
    case $current in *';SecureToken;'*) die "$name has a SecureToken; change its password in System Settings" ;; esac
    old=
    if [ -n "$with_given" ] && [ -n "$bag" ]; then
        # An older kernel would still ask for the former passcode after a rollback.
        case $bag in v1=1*) ! keybag_has "$uid" || die "$(keybag_error 16)" ;; esac
        ask_helper
    else
        case $current in *';ShadowHash;'*)
            ask "Current password of $name"
            old=$answer
            if [ -z "$old" ] || ! password_is "$name" "$old"; then die 'that is not the current password; nothing was changed'; fi ;;
        *) [ -z "$bag" ] || ask_helper ;;
        esac
    fi
    # Before the conversion the kernel refuses a change without looking at the password. Checking it tells a wrong one from a bag that only
    # needs time, and starts the conversion as a login would.
    if [ -n "$old" ] && [ "$(conversion)" = not-started ]; then
        keybag 2 "$uid" "$old" 0
        status=$?
        [ $status != 80 ] || die "$(former_password)"
        [ $status = 0 ] || die "$(keybag_error $status); nothing was changed"
        die "the password is right, and the keybag has started to give each account its own; $(keybag_error 16)"
    fi
    ask_new "$name"
    # The keybag first takes the new password beside the current one, so that whichever the account ends up with opens it.
    if [ -n "$bag" ] && [ -n "$old" ]; then
        keybag 1 "$uid" "$old" "$uid" "$new"
        status=$?
        [ $status != 80 ] || die "$(former_password)"
        [ $status = 0 ] || die "$(keybag_error $status); nothing was changed"
    fi
    case $current in
    *"$MARK"*) ;;
    *) dscl . -append "/Users/$name" AuthenticationAuthority "$MARK" || die 'cannot mark the account' ;;
    esac
    set_password "$name" "$new" || die "the password of $name was not confirmed; run this command again"
    update_auto_login "$name" "$new"
    keychain_left=
    if [ -n "$old" ]; then
        home=$(dscl . -read "/Users/$name" NFSHomeDirectory 2>/dev/null | sed 's/^NFSHomeDirectory: *//')
        update_login_keychain "$name" "$old" "$new"
    fi
    if [ -n "$bag" ]; then
        if [ -n "$old" ]; then
            keybag 2 "$uid" "$new" 0 || die "password set, but the keybag also accepts the former one until you log in with the new one"
        else
            enter_with_helper "$new" "$uid" || die "password set, but the keybag does not know it; run this command again with --with USER"
        fi
        if keybag_has shared; then
            echo "The keybag still accepts the former common password for the device. Once every account has its own: drop-shared $name"
        fi
    fi
    echo "Password set for $name"
    if [ -n "$keychain_left" ]; then
        echo "The login keychain of $name still has the former password. To change it, log in as $name on the screen and run in Terminal:"
        echo '  security set-keychain-password ~/Library/Keychains/login.keychain-db'
    fi
    ;;
drop-shared)
    [ -n "$uid" ] || die "no local user $name"
    keybag_has shared || die 'the keybag has no common password'
    for other in $(echo "$uids" | awk '$2 >= 501 { print $1 ":" $2 }'); do
        keybag_has "${other#*:}" || die "${other%:*} has not logged in since the keybag was converted and still needs the common password"
    done
    ask "Password of $name"
    [ -n "$answer" ] || die 'no password given; nothing was changed'
    keybag 3 "$uid" "$answer" "$SHARED" || die "$(keybag_error $?); nothing was changed"
    echo 'The former common password is no longer accepted'
    ;;
status)
    # No names, uids or passcodes: this can go into a report.
    accounts=0 own=0
    for id in $(echo "$uids" | awk '$2 >= 501 { print $2 }'); do
        accounts=$((accounts + 1))
        ! keybag_has "$id" || own=$((own + 1))
    done
    case $(conversion) in
    none) echo 'no separate keybag passcodes on this system'; exit 0 ;;
    not-started) echo 'not started: every account uses the common passcode; the first login with it starts the conversion' ;;
    waiting) echo 'waiting for confirmation: restart and log in; until then no passcode can change' ;;
    complete) echo 'complete: accounts have their own passcodes' ;;
    esac
    echo "accounts with an own passcode: $own of $accounts"
    if keybag_has shared; then echo 'common passcode: still accepted for the others'; else echo 'common passcode: removed'; fi
    ;;
*) usage ;;
esac
