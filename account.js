(() => {
  const button = document.createElement('button');
  button.className = 'account-button';
  button.textContent = 'Sign in';
  button.setAttribute('aria-haspopup', 'dialog');
  (document.querySelector('.top-actions') || document.querySelector('.topbar')).append(button);

  const dialog = document.createElement('dialog');
  dialog.className = 'account-dialog';
  dialog.setAttribute('aria-labelledby', 'account-title');
  dialog.innerHTML = `
    <button type="button" class="icon-button" aria-label="Close">×</button>
    <h2 id="account-title"></h2>
    <p class="account-info"></p>
    <form>
      <label>Email address
        <input name="email" type="email" autocomplete="email" required>
      </label>
      <label>Password
        <input name="password" type="password" autocomplete="current-password" required>
      </label>
      <label>Confirm password
        <input name="confirm" type="password" autocomplete="new-password" required>
      </label>
      <p role="status"></p>
      <button class="account-button"></button>
    </form>
    <div class="account-links"></div>`;
  document.body.append(dialog);
  const form = dialog.querySelector('form');
  const { email, password, confirm } = form.elements;
  const submit = form.querySelector('button');
  const status = form.querySelector('[role=status]');
  const links = dialog.querySelector('.account-links');
  const screens = {
    login: ['Welcome back', 'Sign in', 'Sign in to StudyBase.', ['forgot', 'signup']],
    signup: ['Create account', 'Create account', 'Use at least 8 characters for your password.', ['login']],
    forgot: ['Reset password', 'Send reset link', 'Enter your email to receive a password reset link.', ['login']],
    update: ['Choose a new password', 'Save password', 'Use at least 8 characters for your new password.', ['account']],
    account: ['Your account', 'Sign out', '', ['update']]
  };
  let auth, user, mode;
  let busy = false;
  const redirect = new URL('/', location.origin).href;
  function show(next, message = '') {
    mode = next;
    const [title, action, description, options] = screens[next];
    dialog.querySelector('h2').textContent = title;
    dialog.querySelector('.account-info').textContent = next === 'account'
      ? 'Signed in as ' + user.email + '. Practice progress and saved questions stay in this browser.'
      : description;
    submit.textContent = action;
    status.textContent = message;
    const newPassword = next === 'signup' || next === 'update';
    password.value = confirm.value = '';
    password.autocomplete = newPassword ? 'new-password' : 'current-password';
    password.minLength = newPassword ? 8 : 1;
    email.disabled = next === 'account' || next === 'update';
    password.disabled = next !== 'login' && !newPassword;
    confirm.disabled = !newPassword;
    for (const input of [email, password, confirm]) input.parentElement.hidden = input.disabled;
    links.replaceChildren();
    for (const target of options) {
      const link = document.createElement('button');
      link.textContent = {login: 'Back to sign in', signup: 'Create account',
        forgot: 'Forgot password?', update: 'Change password', account: 'Back to account'}[target];
      link.onclick = () => show(target);
      links.append(link);
    }
    if (!dialog.open) dialog.showModal();
    dialog.querySelector('input:enabled, form button:enabled')?.focus();
  }

  dialog.querySelector('.icon-button').onclick = () => dialog.close();
  dialog.onclose = () => form.reset();
  dialog.oncancel = event => { if (busy) event.preventDefault(); };
  button.onclick = () => {
    show(user ? 'account' : 'login');
    if (!auth) status.textContent = 'Sign-in is unavailable. Please reload and try again.';
  };

  function setBusy(value) {
    busy = value;
    for (const control of dialog.querySelectorAll('button')) control.disabled = value;
  }
  form.onsubmit = async event => {
    event.preventDefault();
    if (!auth || busy) return;
    if (!confirm.disabled && confirm.value !== password.value) {
      status.textContent = 'Passwords do not match.';
      confirm.focus();
      return;
    }
    const credentials = {email: email.value.trim(), password: password.value};
    setBusy(true);
    status.textContent = 'Please wait…';
    try {
      let result;
      switch (mode) {
        case 'login': result = await auth.signInWithPassword(credentials); break;
        case 'signup':
          result = await auth.signUp({...credentials, options: {emailRedirectTo: redirect}});
          break;
        case 'forgot': result = await auth.resetPasswordForEmail(credentials.email, {redirectTo: redirect}); break;
        case 'update': result = await auth.updateUser({password: password.value}); break;
        case 'account': result = await auth.signOut({scope: 'local'}); break;
      }
      if (result.error) throw result.error;
      if (mode === 'signup' && !result.data.session) {
        show('login', 'Check your email for a confirmation link before signing in.');
      } else if (mode === 'forgot') {
        show('login', 'If your account exists, check your email for a reset link.');
      } else if (mode === 'update') {
        show('account', 'Password updated.');
      } else {
        dialog.close();
      }
    } catch (error) {
      status.textContent = error.status ? error.message : 'Could not connect. Please try again.';
    } finally {
      setBusy(false);
    }
  };

  const hash = new URLSearchParams(location.hash.slice(1));
  const recovery = hash.get('type') === 'recovery' && hash.has('access_token');
  const failed = hash.has('error_description') || new URLSearchParams(location.search).has('error_description');
  if (failed) history.replaceState(null, '', location.pathname);
  auth = window.supabase.createClient(
    'https://zjpghnlbdtgqrtsryvyr.supabase.co',
    'sb_publishable_7Ot3WsTkTX9tzrZVex3rng_-9B08bR1',
    {auth: {persistSession: true, autoRefreshToken: true, detectSessionInUrl: true}}
  ).auth;
  auth.onAuthStateChange((event, session) => {
    const previous = user;
    user = session?.user;
    button.textContent = user ? 'Account' : 'Sign in';
    if (event === 'PASSWORD_RECOVERY' || (event === 'INITIAL_SESSION' && recovery && user && !location.hash)) {
      show('update');
    } else if (event === 'INITIAL_SESSION' && (failed || (recovery && !user))) {
      show(user ? 'account' : 'login', 'This link is invalid or expired. Request a new one.');
    } else if (!busy && dialog.open && previous?.id !== user?.id) {
      show(user ? 'account' : 'login');
    }
  });
})();
