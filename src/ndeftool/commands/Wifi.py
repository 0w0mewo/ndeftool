# -*- coding: utf-8 -*-

import click
import ndef

from ndeftool.cli import command_processor, dmsg


@click.command(short_help="Create an NFC Forum Wifi Simple Config Record.")
@click.argument('wifi')
@click.option('-p', '--psk', default='',
              help="Set PSK")
@command_processor
def cmd(message, **kwargs):
    """The *wifi* command creates an NFC Forum Wifi Simple Config Record with the given
    SSID and WPA2 PSK.

    \b
    Examples:
      ndeftool wifi 'my ssid' | xxd -g 1
      ndeftool wifi -p 'my wifi psk' 'my ssid' print

    """
    dmsg(__name__ + ' ' + str(kwargs))

    if message is None:
        message = []

    ssid = kwargs['wifi']
    psk = kwargs['psk']

    credential = ndef.wifi.Credential()
    credential.set_attribute('network-index', 1)
    credential.set_attribute('ssid', bytes(ssid, 'utf-8'))
    if psk:
        credential.set_attribute('authentication-type', 'Open')
        credential.set_attribute('encryption-type', 'None')
    else:
        credential.set_attribute('authentication-type', 'WPA2-Personal')
        credential.set_attribute('encryption-type', 'AES')
        credential.set_attribute('network-key', bytes(psk, 'utf-8'))
    credential.set_attribute('mac-address', b'\xFF\xFF\xFF\xFF\xFF\xFF')

    wfa_ext = ndef.wifi.WifiAllianceVendorExtension()
    wfa_ext.set_attribute('network-key-shareable', 1)
    credential['vendor-extension'] = [wfa_ext.encode()]

    record = ndef.wifi.WifiSimpleConfigRecord()
    record.name = 'my config token'
    record.set_attribute('credential', credential)
    record.set_attribute('rf-bands', ('2.4GHz', '5.0GHz'))
    wfa_ext = ndef.wifi.WifiAllianceVendorExtension()
    wfa_ext.set_attribute('version-2', 0x20)
    record['vendor-extension'] = [wfa_ext.encode()]

    message.append(record)

    return message