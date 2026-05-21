package com.scanngo.data

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import com.scanngo.ScanNGoApplication
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.runBlocking

private val Context.dataStore: DataStore<Preferences> by preferencesDataStore(name = "session_prefs")

object SessionManager {
    private val dataStore = ScanNGoApplication.instance.dataStore

    private val ACCESS_TOKEN = stringPreferencesKey("access_token")
    private val REFRESH_TOKEN = stringPreferencesKey("refresh_token")
    private val USER_ID = stringPreferencesKey("user_id")
    private val FULL_NAME = stringPreferencesKey("full_name")
    private val ROLE = stringPreferencesKey("role")
    private val IS_LOGGED_IN = booleanPreferencesKey("is_logged_in")
    private val SELECTED_STORE_JSON = stringPreferencesKey("selected_store_json")

    val selectedStoreFlow: Flow<String?> = dataStore.data.map { preferences ->
        preferences[SELECTED_STORE_JSON]
    }

    val accessTokenFlow: Flow<String?> = dataStore.data.map { preferences ->
        preferences[ACCESS_TOKEN]
    }

    val refreshTokenFlow: Flow<String?> = dataStore.data.map { preferences ->
        preferences[REFRESH_TOKEN]
    }

    val userIdFlow: Flow<String?> = dataStore.data.map { preferences ->
        preferences[USER_ID]
    }

    val fullNameFlow: Flow<String?> = dataStore.data.map { preferences ->
        preferences[FULL_NAME]
    }

    val roleFlow: Flow<String?> = dataStore.data.map { preferences ->
        preferences[ROLE]
    }

    val isLoggedInFlow: Flow<Boolean> = dataStore.data.map { preferences ->
        preferences[IS_LOGGED_IN] ?: false
    }

    fun getAccessToken(): String? = runBlocking {
        accessTokenFlow.first()
    }

    fun getRefreshToken(): String? = runBlocking {
        refreshTokenFlow.first()
    }

    fun getRole(): String? = runBlocking {
        roleFlow.first()
    }

    suspend fun saveSession(
        accessToken: String,
        refreshToken: String,
        userId: String,
        fullName: String,
        role: String
    ) {
        dataStore.edit { preferences ->
            preferences[ACCESS_TOKEN] = accessToken
            preferences[REFRESH_TOKEN] = refreshToken
            preferences[USER_ID] = userId
            preferences[FULL_NAME] = fullName
            preferences[ROLE] = role
            preferences[IS_LOGGED_IN] = true
        }
    }

    suspend fun updateAccessToken(accessToken: String) {
        dataStore.edit { preferences ->
            preferences[ACCESS_TOKEN] = accessToken
        }
    }

    suspend fun clearSession() {
        dataStore.edit { preferences ->
            preferences.remove(ACCESS_TOKEN)
            preferences.remove(REFRESH_TOKEN)
            preferences.remove(USER_ID)
            preferences.remove(FULL_NAME)
            preferences.remove(ROLE)
            preferences.remove(SELECTED_STORE_JSON)
            preferences[IS_LOGGED_IN] = false
        }
    }

    fun getSelectedStoreJson(): String? = runBlocking {
        selectedStoreFlow.first()
    }

    suspend fun saveSelectedStore(storeJson: String) {
        dataStore.edit { preferences ->
            preferences[SELECTED_STORE_JSON] = storeJson
        }
    }

    suspend fun clearSelectedStore() {
        dataStore.edit { preferences ->
            preferences.remove(SELECTED_STORE_JSON)
        }
    }
}
