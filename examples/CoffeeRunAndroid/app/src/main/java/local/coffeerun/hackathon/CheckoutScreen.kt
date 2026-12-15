package local.coffeerun.hackathon

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.IconButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel

private val Ink = Color(0xFF302E38)
private val Accent = Color(0xFF4740A1)
private val ScreenGradient = Brush.linearGradient(
    colors = listOf(
        Color(0xFFEBEFFA),
        Color(0xFFE8D9FC),
        Color(0xFFF7EDF2),
        Color(0xFFF5B8D1),
    )
)
private val ArchGradient = Brush.radialGradient(
    colors = listOf(
        Color(0xFF5E6BCC),
        Color(0xFF8A85CC),
        Color(0xFFDbadCC),
        Color.Transparent,
    )
)

@Composable
fun CheckoutScreen(
    viewModel: CheckoutViewModel = viewModel(),
) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    val unitPrice = CheckoutPricing().quote(cups = 1, promo = "", pickup = true).subtotal

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(ScreenGradient)
            .safeDrawingPadding()
    ) {
        Scaffold(
            containerColor = Color.Transparent,
            bottomBar = {
                ReservationDock(
                    total = state.price.total,
                    cups = state.cups,
                    secondsRemaining = state.secondsRemaining,
                    onReserve = viewModel::reserve,
                    onCancel = viewModel::cancelReservation,
                )
            }
        ) { innerPadding ->
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(innerPadding)
                    .verticalScroll(rememberScrollState())
                    .padding(horizontal = 20.dp, vertical = 16.dp),
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text(
                        text = "Coffee Run",
                        fontSize = 22.sp,
                        fontFamily = FontFamily.Serif,
                        color = Ink,
                    )
                    Text(
                        text = "Москва",
                        fontSize = 15.sp,
                        color = Ink,
                    )
                }

                Spacer(modifier = Modifier.height(28.dp))

                Text(
                    text = "Капучино",
                    fontSize = 44.sp,
                    fontFamily = FontFamily.Serif,
                    color = Ink,
                    modifier = Modifier.semantics { heading() },
                )
                Text(
                    text = "$unitPrice ₽ за чашку",
                    fontSize = 15.sp,
                    color = Ink.copy(alpha = 0.65f),
                )

                Spacer(modifier = Modifier.height(18.dp))

                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(ArchGradient, shape = RoundedCornerShape(140.dp))
                ) {
                    Column(
                        verticalArrangement = Arrangement.spacedBy(12.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                    ) {
                        Column(
                            modifier = Modifier.padding(vertical = 20.dp),
                            horizontalAlignment = Alignment.CenterHorizontally,
                            verticalArrangement = Arrangement.spacedBy(12.dp),
                        ) {
                            Text(
                                text = "Количество",
                                fontSize = 17.sp,
                                fontWeight = FontWeight.SemiBold,
                                color = Color.White,
                            )
                            Surface(
                                shape = CircleShape,
                                color = Color.White.copy(alpha = 0.84f),
                                modifier = Modifier.widthIn(max = 250.dp),
                            ) {
                                Row(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(horizontal = 8.dp, vertical = 4.dp),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically,
                                ) {
                                    IconButton(
                                        onClick = { viewModel.changeCups(-1) },
                                        enabled = state.cups > 0,
                                        modifier = Modifier.semantics {
                                            contentDescription = "Уменьшить количество"
                                        },
                                    ) {
                                        Text("−", fontSize = 20.sp, color = Ink)
                                    }
                                    Text(
                                        text = "${state.cups} шт.",
                                        fontSize = 22.sp,
                                        fontFamily = FontFamily.Serif,
                                        color = Ink,
                                    )
                                    IconButton(
                                        onClick = { viewModel.changeCups(1) },
                                        enabled = state.cups < 12,
                                        modifier = Modifier.semantics {
                                            contentDescription = "Увеличить количество"
                                        },
                                    ) {
                                        Text("+", fontSize = 20.sp, color = Ink)
                                    }
                                }
                            }
                        }

                        GlassCard {
                            OutlinedTextField(
                                value = state.promo,
                                onValueChange = viewModel::updatePromo,
                                label = { Text("Промокод") },
                                singleLine = true,
                                keyboardOptions = KeyboardOptions(
                                    capitalization = KeyboardCapitalization.Characters,
                                    autoCorrectEnabled = false,
                                ),
                                modifier = Modifier.fillMaxWidth(),
                            )
                            HorizontalDivider(modifier = Modifier.padding(vertical = 8.dp))
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically,
                            ) {
                                Text("Самовывоз", color = Ink)
                                Switch(
                                    checked = state.pickup,
                                    onCheckedChange = viewModel::setPickup,
                                )
                            }
                        }

                        if (!state.pickup) {
                            GlassCard {
                                Text(
                                    text = "Погода для доставки",
                                    fontSize = 20.sp,
                                    fontFamily = FontFamily.Serif,
                                    color = Ink,
                                )
                                Spacer(modifier = Modifier.height(6.dp))
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically,
                                ) {
                                    Text("Москва", color = Ink)
                                    WeatherStatusRow(
                                        weather = state.weather,
                                        onRefresh = viewModel::refreshWeather,
                                    )
                                }
                            }
                        }

                        GlassCard {
                            Text(
                                text = "Стоимость",
                                fontSize = 22.sp,
                                fontFamily = FontFamily.Serif,
                                color = Ink,
                            )
                            Spacer(modifier = Modifier.height(7.dp))
                            PriceRow("Кофе", "${state.price.subtotal} ₽")
                            PriceRow("Скидка", "${state.price.discount} ₽")
                            PriceRow("Доставка", "${state.price.delivery} ₽")
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun WeatherStatusRow(
    weather: WeatherState,
    onRefresh: () -> Unit,
) {
    when (weather) {
        WeatherState.Idle -> {
            TextButton(onClick = onRefresh) {
                Text("Проверить погоду", color = Accent)
            }
        }
        WeatherState.Loading -> {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                CircularProgressIndicator(modifier = Modifier.size(16.dp), strokeWidth = 2.dp)
                Text("Загружаем прогноз", color = Ink)
            }
        }
        is WeatherState.Loaded -> {
            Column(horizontalAlignment = Alignment.End) {
                Text("Температура: ${weather.current.temperature2m} °C", color = Ink)
                if (weather.current.precipitation > 0) {
                    Text("Идут осадки", color = Ink)
                }
                TextButton(onClick = onRefresh) {
                    Text("Обновить", color = Accent)
                }
            }
        }
        WeatherState.Failed -> {
            Column(horizontalAlignment = Alignment.End) {
                Text("Прогноз недоступен", color = Ink)
                TextButton(onClick = onRefresh) {
                    Text("Повторить", color = Accent)
                }
            }
        }
    }
}

@Composable
private fun ReservationDock(
    total: Int,
    cups: Int,
    secondsRemaining: Int,
    onReserve: () -> Unit,
    onCancel: () -> Unit,
) {
    Surface(
        shape = RoundedCornerShape(36.dp),
        color = Color.White.copy(alpha = 0.86f),
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp),
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(start = 16.dp, end = 9.dp, top = 9.dp, bottom = 9.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column {
                Text("Итого", fontSize = 12.sp, color = Ink)
                Text(
                    text = "$total ₽",
                    fontSize = 22.sp,
                    fontFamily = FontFamily.Serif,
                    color = Ink,
                )
            }
            if (secondsRemaining > 0) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(
                        text = String.format("Осталось %d:%02d", secondsRemaining / 60, secondsRemaining % 60),
                        fontSize = 12.sp,
                        color = Ink,
                    )
                    Button(
                        onClick = onCancel,
                        shape = CircleShape,
                        colors = ButtonDefaults.buttonColors(containerColor = Ink, contentColor = Color.White),
                    ) {
                        Text("Отменить бронь")
                    }
                }
            } else {
                Button(
                    onClick = onReserve,
                    enabled = cups > 0,
                    shape = CircleShape,
                    colors = ButtonDefaults.buttonColors(containerColor = Ink, contentColor = Color.White),
                ) {
                    Text("Забронировать на 5 минут")
                }
            }
        }
    }
}

@Composable
private fun GlassCard(
    content: @Composable () -> Unit,
) {
    Surface(
        shape = RoundedCornerShape(27.dp),
        color = Color.White.copy(alpha = 0.76f),
        border = BorderStroke(1.dp, Color.White.copy(alpha = 0.72f)),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 20.dp, vertical = 13.dp),
        ) {
            content()
        }
    }
}

@Composable
private fun PriceRow(label: String, value: String) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 2.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
    ) {
        Text(label, color = Ink)
        Text(value, color = Ink)
    }
}
