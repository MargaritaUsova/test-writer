package local.coffeerun.hackathon

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

sealed interface WeatherState {
    data object Idle : WeatherState
    data object Loading : WeatherState
    data class Loaded(val current: DeliveryWeather.Current) : WeatherState
    data object Failed : WeatherState
}

data class CheckoutUiState(
    val cups: Int = 2,
    val promo: String = "",
    val pickup: Boolean = false,
    val weather: WeatherState = WeatherState.Idle,
    val secondsRemaining: Int = 0,
    val price: PriceBreakdown = CheckoutPricing().quote(cups = 2, promo = "", pickup = false),
)

class CheckoutViewModel(application: Application) : AndroidViewModel(application) {
    private val pricing = CheckoutPricing()
    private val weatherService = WeatherService()
    private val reservations = ReservationStore(application)

    private val _uiState = MutableStateFlow(
        CheckoutUiState(secondsRemaining = reservations.secondsRemaining())
    )
    val uiState: StateFlow<CheckoutUiState> = _uiState.asStateFlow()

    init {
        viewModelScope.launch {
            while (true) {
                delay(1_000L)
                updateCountdown()
            }
        }
    }

    fun changeCups(delta: Int) {
        _uiState.update { state ->
            val nextCups = (state.cups + delta).coerceIn(0, 12)
            state.copy(
                cups = nextCups,
                price = pricing.quote(cups = nextCups, promo = state.promo, pickup = state.pickup),
            )
        }
    }

    fun updatePromo(promo: String) {
        _uiState.update { state ->
            state.copy(
                promo = promo,
                price = pricing.quote(cups = state.cups, promo = promo, pickup = state.pickup),
            )
        }
    }

    fun setPickup(pickup: Boolean) {
        _uiState.update { state ->
            state.copy(
                pickup = pickup,
                price = pricing.quote(cups = state.cups, promo = state.promo, pickup = pickup),
            )
        }
    }

    fun refreshWeather() {
        viewModelScope.launch {
            _uiState.update { it.copy(weather = WeatherState.Loading) }
            val nextWeather = try {
                WeatherState.Loaded(weatherService.current())
            } catch (_: Exception) {
                WeatherState.Failed
            }
            _uiState.update { it.copy(weather = nextWeather) }
        }
    }

    fun reserve() {
        if (_uiState.value.cups <= 0) return
        reservations.start()
        updateCountdown()
    }

    fun cancelReservation() {
        reservations.cancel()
        updateCountdown()
    }

    fun updateCountdown() {
        val remaining = reservations.secondsRemaining()
        _uiState.update { state ->
            if (state.secondsRemaining == remaining) state else state.copy(secondsRemaining = remaining)
        }
    }
}
