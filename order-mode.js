/* 价格页「下单」按钮的开关 —— 只改下面这一行：
   'system'   = 点「下单」直接跳到自助下单系统 order.yzstudio.com.my（客户在那边选金额、付款）
   'whatsapp' = 原来的方式：弹窗选金额 → 发 WhatsApp 给客服
   系统不稳定时改成 'whatsapp'，推上去后几分钟内全站恢复原样。
   也可以用 _tools/order-switch.ps1 一键切换。 */
window.YZ_ORDER_MODE = 'system';
