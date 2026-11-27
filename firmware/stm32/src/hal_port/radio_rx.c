#include "hal_port/radio_rx.h"
#include "stm32f3xx_hal.h"
#include <string.h>

static UART_HandleTypeDef uart;
static ibus_t receiver;

void radio_rx_init(void) {
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_USART3_CLK_ENABLE();

    GPIO_InitTypeDef pin = {0};
    pin.Pin = GPIO_PIN_11;
    pin.Mode = GPIO_MODE_AF_PP;
    pin.Pull = GPIO_PULLUP;
    pin.Alternate = GPIO_AF7_USART3;
    HAL_GPIO_Init(GPIOB, &pin);

    uart.Instance = USART3;
    uart.Init.BaudRate = 115200;
    uart.Init.WordLength = UART_WORDLENGTH_8B;
    uart.Init.StopBits = UART_STOPBITS_1;
    uart.Init.Parity = UART_PARITY_NONE;
    uart.Init.Mode = UART_MODE_RX;
    uart.Init.OverSampling = UART_OVERSAMPLING_16;
    if (HAL_UART_Init(&uart) != HAL_OK)
        return;
    HAL_NVIC_SetPriority(USART3_IRQn, 2u, 0u);
    HAL_NVIC_EnableIRQ(USART3_IRQn);
    __HAL_UART_ENABLE_IT(&uart, UART_IT_RXNE);
}

void USART3_IRQHandler(void) {
    const uint32_t status = USART3->ISR;
    const uint32_t errors = status & (USART_ISR_ORE | USART_ISR_NE | USART_ISR_FE | USART_ISR_PE);
    if (errors) {
        USART3->ICR = USART_ICR_ORECF | USART_ICR_NCF | USART_ICR_FECF | USART_ICR_PECF;
        if (status & USART_ISR_RXNE)
            (void)USART3->RDR;
        receiver.used = 0;
        return;
    }
    if (status & USART_ISR_RXNE)
        ibus_feed(&receiver, (uint8_t)USART3->RDR, HAL_GetTick());
}

uint8_t radio_rx_snapshot(uint16_t channels[IBUS_CHANNELS]) {
    const uint32_t irq_state = __get_PRIMASK();
    __disable_irq();
    if (receiver.valid && HAL_GetTick() - receiver.last_frame_ms > IBUS_MAX_AGE_MS)
        receiver.valid = 0;
    const uint8_t fresh = receiver.valid;
    if (fresh)
        memcpy(channels, receiver.channels, sizeof(receiver.channels));
    __set_PRIMASK(irq_state);
    return fresh;
}
