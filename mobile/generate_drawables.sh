mkdir -p app/src/main/res/drawable

cat << 'XML' > app/src/main/res/drawable/bg_edit_text.xml
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#FAFAFA" />
    <stroke android:width="1dp" android:color="#E0E0E0" />
    <corners android:radius="12dp" />
</shape>
XML

cat << 'XML' > app/src/main/res/drawable/bg_button_orange.xml
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <gradient android:startColor="#FFB75E" android:endColor="#FF8C00" android:angle="0" />
    <corners android:radius="12dp" />
</shape>
XML

cat << 'XML' > app/src/main/res/drawable/bg_button_outline.xml
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@android:color/transparent" />
    <stroke android:width="1dp" android:color="#E0E0E0" />
    <corners android:radius="12dp" />
</shape>
XML

cat << 'XML' > app/src/main/res/drawable/bg_circle_icon.xml
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <solid android:color="#FFF0E0" />
    <stroke android:width="1dp" android:color="#FFE0B2" />
</shape>
XML

cat << 'XML' > app/src/main/res/drawable/ic_phone.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M17,1.01L7,1C5.9,1 5,1.9 5,3v18c0,1.1 0.9,2 2,2h10c1.1,0 2,-0.9 2,-2V3C19,1.9 18.1,1.01 17,1.01zM14,21h-4v-1h4V21zM17,18H7V6h10V18z" android:fillColor="#000000"/>
</vector>
XML

cat << 'XML' > app/src/main/res/drawable/ic_lock.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M18,8h-1V6c0,-2.76 -2.24,-5 -5,-5S7,3.24 7,6v2H6c-1.1,0 -2,0.9 -2,2v10c0,1.1 0.9,2 2,2h12c1.1,0 2,-0.9 2,-2V10C20,8.9 19.1,8 18,8zM9,6c0,-1.66 1.34,-3 3,-3s3,1.34 3,3v2H9V6zM18,20H6V10h12V20zM12,17c1.1,0 2,-0.9 2,-2c0,-1.1 -0.9,-2 -2,-2s-2,0.9 -2,2C10,16.1 10.9,17 12,17z" android:fillColor="#000000"/>
</vector>
XML

cat << 'XML' > app/src/main/res/drawable/ic_eye.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M12,4.5C7,4.5 2.73,7.61 1,12c1.73,4.39 6,7.5 11,7.5s9.27,-3.11 11,-7.5C21.27,7.61 17,4.5 12,4.5zM12,17c-2.76,0 -5,-2.24 -5,-5s2.24,-5 5,-5s5,2.24 5,5S14.76,17 12,17zM12,9c-1.66,0 -3,1.34 -3,3s1.34,3 3,3s3,-1.34 3,-3S13.66,9 12,9z" android:fillColor="#000000"/>
</vector>
XML

cat << 'XML' > app/src/main/res/drawable/ic_qr_code.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M3,11h8V3H3V11zM5,5h4v4H5V5zM3,21h8v-8H3V21zM5,15h4v4H5V15zM13,3v8h8V3H13zM19,9h-4V5h4V9zM13,13h2v2h-2zM15,15h2v2h-2zM13,17h2v2h-2zM17,13h2v2h-2zM19,15h2v2h-2zM17,17h2v2h-2zM19,19h2v2h-2z" android:fillColor="#000000"/>
</vector>
XML

cat << 'XML' > app/src/main/res/drawable/ic_cart.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M7,18c-1.1,0 -1.99,0.9 -1.99,2S5.9,22 7,22s2,-0.9 2,-2S8.1,18 7,18zM17,18c-1.1,0 -1.99,0.9 -1.99,2s0.89,2 1.99,2s2,-0.9 2,-2S18.1,18 17,18zM7.17,14.75l0.03,-0.12l1.68,-3.06L18.3,11.5c0.53,-0.1 0.96,-0.47 1.16,-0.96l2.35,-5.9C21.94,4.32 21.72,4 21.36,4H5.21l-0.94,-2H1v2h2l3.6,7.59l-1.35,2.44C4.52,15.37 5.48,17 7,17h12v-2H7l0.17,-0.25z" android:fillColor="#000000"/>
</vector>
XML

cat << 'XML' > app/src/main/res/drawable/ic_bolt.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M11,21h-1l1,-7H7.5c-0.58,0 -0.57,-0.32 -0.38,-0.66C7.67,12.37 9.07,9.87 11.5,5h1l-1,7h3.5c0.49,0 0.56,0.33 0.47,0.51l-0.07,0.15C12.96,17.55 11,21 11,21z" android:fillColor="#000000"/>
</vector>
XML

cat << 'XML' > app/src/main/res/drawable/ic_person.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M12,12c2.21,0 4,-1.79 4,-4s-1.79,-4 -4,-4s-4,1.79 -4,4S9.79,12 12,12zM12,14c-2.67,0 -8,1.34 -8,4v2h16v-2C20,15.34 14.67,14 12,14z" android:fillColor="#000000"/>
</vector>
XML

cat << 'XML' > app/src/main/res/drawable/ic_shield_check.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M12,1L3,5v6c0,5.55 3.84,10.74 9,12c5.16,-1.26 9,-6.45 9,-12V5L12,1zM10,17l-4,-4l1.41,-1.41L10,14.17l6.59,-6.59L18,9L10,17z" android:fillColor="#FF8C00"/>
</vector>
XML

