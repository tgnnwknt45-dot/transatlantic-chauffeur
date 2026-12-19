import re, pathlib
m = pathlib.Path('android/app/src/main/AndroidManifest.xml'); s = m.read_text()
perms = ['ACCESS_FINE_LOCATION', 'ACCESS_COARSE_LOCATION', 'POST_NOTIFICATIONS', 'VIBRATE', 'WAKE_LOCK']
add = ''.join(f'    <uses-permission android:name="android.permission.{p}" />\n' for p in perms if p not in s)
s = s.replace('<application', add + '    <application', 1); m.write_text(s)
for st in pathlib.Path('android/app/src/main/res/values').glob('styles.xml'):
    t = st.read_text()
    t = re.sub(r'(<style name="AppTheme\.NoActionBar"[^>]*>)', r'\1\n        <item name="android:statusBarColor">#07090d</item>\n        <item name="android:navigationBarColor">#07090d</item>', t, 1)
    st.write_text(t)
print('Android prêt')

# Icône de l'application (boussole dorée)
import shutil
res = pathlib.Path('android/app/src/main/res')
for d in ['mdpi', 'hdpi', 'xhdpi', 'xxhdpi', 'xxxhdpi']:
    t = res / f'mipmap-{d}'; t.mkdir(parents=True, exist_ok=True)
    shutil.copy(f'icons/{d}.png', t / 'ic_launcher.png')
    shutil.copy(f'icons/{d}.png', t / 'ic_launcher_foreground.png')
    shutil.copy(f'icons/{d}_round.png', t / 'ic_launcher_round.png')
shutil.rmtree(res / 'mipmap-anydpi-v26', ignore_errors=True)
print('Icône ajoutée')

# Écran allumé pendant l'utilisation (chauffeur au volant)
for p in pathlib.Path('android/app/src/main/java').rglob('MainActivity.java'):
    t = p.read_text()
    if 'FLAG_KEEP_SCREEN_ON' not in t:
        t = t.replace('public class MainActivity extends BridgeActivity {}', 'public class MainActivity extends BridgeActivity {\n    @Override\n    public void onCreate(android.os.Bundle savedInstanceState) {\n        super.onCreate(savedInstanceState);\n        getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);\n    }\n}')
        p.write_text(t)
print('Écran allumé')

# Localisation en arrière-plan : service au premier plan + permissions
m = pathlib.Path('android/app/src/main/AndroidManifest.xml'); s = m.read_text()
for p in ['FOREGROUND_SERVICE', 'FOREGROUND_SERVICE_LOCATION']:
    if p not in s:
        s = s.replace('<application', f'    <uses-permission android:name="android.permission.{p}" />\n    <application', 1)
if 'BackgroundGeolocationService' not in s:
    svc = '\n        <service android:name="com.equimaps.capacitor_background_geolocation.BackgroundGeolocationService" android:enabled="true" android:exported="true" android:foregroundServiceType="location" />'
    s = re.sub(r'(<application[^>]*>)', lambda mo: mo.group(1) + svc, s, 1)
m.write_text(s)
print('GPS arrière-plan prêt')
