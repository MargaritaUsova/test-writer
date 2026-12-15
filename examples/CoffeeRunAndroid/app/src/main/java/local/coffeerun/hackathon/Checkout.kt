package local.coffeerun.hackathon

import android.content.Context
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import kotlin.math.ceil
import kotlin.math.max
import kotlin.math.min

data class PriceBreakdown(
    val subtotal: Int,
    val discount: Int,
    val delivery: Int,
) {
    val total: Int get() = subtotal - discount + delivery
}

class CheckoutPricing {
    // All amounts are in whole rubles.
    fun quote(cups: Int, promo: String, pickup: Boolean): PriceBreakdown {
        val subtotal = max(0, cups) * 240
        val code = promo.trim().uppercase()
        val discount = when {
            code == "FIRST" && subtotal >= 480 -> min(subtotal / 5, 200)
            code == "TEAM" && cups >= 4 -> 150
            else -> 0
        }
        val discounted = subtotal - discount
        val delivery = if (pickup || subtotal == 0 || discounted >= 900) 0 else 149
        return PriceBreakdown(subtotal = subtotal, discount = discount, delivery = delivery)
    }
}

@Serializable
data class DeliveryWeather(
    val current: Current,
) {
    @Serializable
    data class Current(
        @SerialName("temperature_2m") val temperature2m: Double,
        val precipitation: Double,
    )
}

class WeatherService {
    private val json = Json { ignoreUnknownKeys = true }

    suspend fun current(): DeliveryWeather.Current = withContext(Dispatchers.IO) {
        val url = URL(
            "https://api.open-meteo.com/v1/forecast?latitude=55.75&longitude=37.62&current=temperature_2m,precipitation"
        )
        val connection = (url.openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            connectTimeout = 10_000
            readTimeout = 10_000
        }
        try {
            val code = connection.responseCode
            if (code !in 200 until 300) {
                throw IOException("Unexpected HTTP status: $code")
            }
            val body = connection.inputStream.bufferedReader().use { it.readText() }
            json.decodeFromString<DeliveryWeather>(body).current
        } finally {
            connection.disconnect()
        }
    }
}

class ReservationStore(context: Context) {
    private val prefs = context.getSharedPreferences("coffee_run_prefs", Context.MODE_PRIVATE)
    private val key = "coffeeRun.reservationExpiryMillis"

    fun start() {
        val deadlineMillis = System.currentTimeMillis() + 5 * 60 * 1000L
        prefs.edit().putLong(key, deadlineMillis).apply()
    }

    fun secondsRemaining(): Int {
        if (!prefs.contains(key)) return 0
        val deadlineMillis = prefs.getLong(key, 0L)
        val diffSeconds = (deadlineMillis - System.currentTimeMillis()) / 1000.0
        return max(0, ceil(diffSeconds).toInt())
    }

    fun cancel() {
        prefs.edit().remove(key).apply()
    }
}
