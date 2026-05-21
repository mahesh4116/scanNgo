package com.scanngo

import android.app.Application

class ScanNGoApplication : Application() {
    override fun onCreate() {
        super.onCreate()
        instance = this
    }

    companion object {
        lateinit var instance: ScanNGoApplication
            private set
    }
}
