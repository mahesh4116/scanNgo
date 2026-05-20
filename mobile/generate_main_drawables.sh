mkdir -p app/src/main/res/drawable

# Bell Icon
cat << 'XML' > app/src/main/res/drawable/ic_bell.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M12,22c1.1,0 2,-0.9 2,-2h-4c0,1.1 0.9,2 2,2zm6,-6v-5c0,-3.07 -1.63,-5.64 -4.5,-6.32V4c0,-0.83 -0.67,-1.5 -1.5,-1.5s-1.5,0.67 -1.5,1.5v0.68C7.64,5.36 6,7.92 6,11v5l-2,2v1h16v-1l-2,-2z" android:fillColor="#000000"/>
</vector>
XML

# Offers Tag Icon
cat << 'XML' > app/src/main/res/drawable/ic_offers.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M21.41,11.58l-9,-9C12.05,2.22 11.55,2 11,2H4C2.9,2 2,2.9 2,4v7c0,0.55 0.22,1.05 0.59,1.41l9,9c0.36,0.36 0.86,0.59 1.41,0.59c0.55,0 1.05,-0.22 1.41,-0.59l7,-7c0.36,-0.36 0.59,-0.86 0.59,-1.41C22,12.45 21.78,11.95 21.41,11.58zM5.5,7C4.67,7 4,6.33 4,5.5S4.67,4 5.5,4S7,4.67 7,5.5S6.33,7 5.5,7z" android:fillColor="#000000"/>
</vector>
XML

# AI Assistant Icon (Robot)
cat << 'XML' > app/src/main/res/drawable/ic_ai_assistant.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M12,2C10.9,2 10,2.9 10,4c0,1.1 0.9,2 2,2s2,-0.9 2,-2C14,2.9 13.1,2 12,2zM21,11c-1.66,0 -3,1.34 -3,3h-2c0,-2.21 -1.79,-4 -4,-4H12c-2.21,0 -4,1.79 -4,4H6c0,-1.66 -1.34,-3 -3,-3v-2c2.76,0 5,-2.24 5,-5H16c0,2.76 2.24,5 5,5V11zM7,15c-1.1,0 -2,0.9 -2,2s0.9,2 2,2s2,-0.9 2,-2S8.1,15 7,15zM17,15c-1.1,0 -2,0.9 -2,2s0.9,2 2,2s2,-0.9 2,-2S18.1,15 17,15z" android:fillColor="#000000"/>
</vector>
XML

# Add Icon Orange
cat << 'XML' > app/src/main/res/drawable/ic_add_orange.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M19,13h-6v6h-2v-6H5v-2h6V5h2v6h6V13z" android:fillColor="#FF8C00"/>
</vector>
XML

# Home Icon
cat << 'XML' > app/src/main/res/drawable/ic_home.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M10,20v-6h4v6h5v-8h3L12,3L2,12h3v8H10z" android:fillColor="#FF8C00"/>
</vector>
XML

# Orders Icon
cat << 'XML' > app/src/main/res/drawable/ic_orders_list.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M19,3H5C3.9,3 3.01,3.9 3.01,5L3,21h18V5C21,3.9 20.1,3 19,3zM19,19H5V5h14V19zM7,7h10v2H7V7zM7,11h10v2H7V11zM7,15h7v2H7V15z" android:fillColor="#000000"/>
</vector>
XML

# Wallet Icon
cat << 'XML' > app/src/main/res/drawable/ic_wallet.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M21,7.28V5c0,-1.1 -0.9,-2 -2,-2H5C3.89,3 3,3.9 3,5v14c0,1.1 0.89,2 2,2h14c1.1,0 2,-0.9 2,-2v-2.28c0.59,-0.35 1,-0.98 1,-1.72V9C22,8.26 21.59,7.63 21,7.28zM20,9c-0.55,0 -1,0.45 -1,1s0.45,1 1,1S20,9.55 20,9zM5,5h14v2h-6c-1.1,0 -2,0.9 -2,2v6c0,1.1 0.9,2 2,2h6v2H5V5z" android:fillColor="#FF8C00"/>
</vector>
XML

# Star Badge Icon
cat << 'XML' > app/src/main/res/drawable/ic_star_badge.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M12,2l3.09,6.26L22,9.27l-5,4.87 1.18,6.88L12,17.77l-6.18,3.25L7,14.14 2,9.27l6.91,-1.01L12,2z" android:fillColor="#FF8C00"/>
</vector>
XML

# Arrow Right
cat << 'XML' > app/src/main/res/drawable/ic_arrow_right.xml
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:pathData="M8.59,16.59L13.17,12 8.59,7.41 10,6l6,6 -6,6z" android:fillColor="#000000"/>
</vector>
XML

cat << 'XML' > app/src/main/res/drawable/bg_hero_gradient.xml
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <gradient android:startColor="#FFF3E0" android:endColor="#FFE0B2" android:angle="45" />
    <corners android:radius="16dp" />
</shape>
XML

cat << 'XML' > app/src/main/res/drawable/bg_promo_dark.xml
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <gradient android:startColor="#212121" android:endColor="#000000" android:angle="0" />
    <corners android:radius="16dp" />
</shape>
XML

cat << 'XML' > app/src/main/res/drawable/bg_rounded_box_light.xml
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#FAFAFA" />
    <corners android:radius="16dp" />
    <stroke android:width="1dp" android:color="#EEEEEE" />
</shape>
XML

cat << 'XML' > app/src/main/res/drawable/bg_button_outline_orange.xml
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@android:color/transparent" />
    <stroke android:width="1dp" android:color="#FF8C00" />
    <corners android:radius="24dp" />
</shape>
XML

cat << 'XML' > app/src/main/res/drawable/bg_circle_outline.xml
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <solid android:color="#FFFFFF" />
    <stroke android:width="1dp" android:color="#E0E0E0" />
</shape>
XML

cat << 'XML' > app/src/main/res/drawable/bg_product_card.xml
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#FFFFFF" />
    <corners android:radius="12dp" />
    <stroke android:width="1dp" android:color="#EEEEEE" />
</shape>
XML

